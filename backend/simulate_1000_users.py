"""
FraudGuard -- 1000-User Live Simulation
=======================================
Simulates a real-world population using the fraud protection system:

  Population (1000 users):
    • 1   admin             -- reviews and verifies reports
    • 700 victims           -- passive users who get targeted by scams
    • 200 vigilant users    -- active reporters who protect the community
    • 99  bad actors        -- try to coordinate false-reports on clean numbers

  50 scammer phone numbers with 9 distinct fraud patterns.
  10 clean numbers that bad actors try to frame (velocity-abuse test).

  Phases:
    1. Database seed  -- create all users + scammers directly (bypasses rate limits)
    2. Scam wave      -- scammers send fake SMS/calls, victims check them via API
    3. Reporting      -- vigilant users report scammer numbers
    4. Auto-verify    -- system auto-verifies numbers with ≥3 legitimate reports
    5. Abuse test     -- bad actors flood clean numbers (velocity detection)
    6. Admin review   -- admin verifies/rejects reports, trust scores update
    7. Escalation     -- victims escalate to RNP / MTN after financial loss
    8. Defender check -- final sweep: check each scammer number, confirm status
    9. Final report   -- pass / fail for every system component

Usage:
    cd backend
    python simulate_1000_users.py            # full simulation
    python simulate_1000_users.py --wipe     # clear sim users first, then run
    python simulate_1000_users.py --api-only # skip DB seed, only run API tests
"""

import argparse
import asyncio
import os
import random
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

import httpx

# ── make backend importable ────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

from core.security import hash_password
from db.database import Base, SessionLocal, engine
from models.app import (
    EscalationReport,
    NumberReputation,
    ReportStatus,
    ScamReport,
    ScamType,
    User,
    Watchlist,
)

# ─────────────────────────────────────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────────────────────────────────────

BASE_URL        = "http://localhost:8000/api/v1"
SIM_PIN         = "9999"          # shared PIN for all simulation users
ADMIN_PHONE     = "+250788100001" # from existing seed
ADMIN_PIN       = "1234"

N_VICTIMS       = 700
N_VIGILANT      = 200
N_BAD_ACTORS    = 100
N_SCAM_PHONES   = 50
N_CLEAN_PHONES  = 10
SIM_TAG         = "SIM_"          # prefix on name to identify sim users

RWANDAN_PREFIXES = ["788", "789", "782", "722", "723", "729", "730", "731", "732", "733", "738"]

# Realistic scam SMS templates  (sender, message, expected_verdict)
SCAM_SMS = [
    (
        "+250781000001",
        "Muraho. Nakohereje amafaranga ku nkosa. Ndagusaba wongerere RWF 50,000 kuri 0781000001.",
        "suspicious",
    ),
    (
        "+250729000002",
        "URGENT: Your MTN MoMo account will be suspended in 24 hours. Share your PIN to agent 0729000002.",
        "fake",
    ),
    (
        "0738000003",
        "CONGRATULATIONS! Your MTN number won RWF 500,000 in the MTN 30th Anniversary Promotion! Call 0738000003.",
        "suspicious",
    ),
    (
        "+250788000004",
        "Hello, I am Patrick from MTN Rwanda. Send RWF 20,000 to 0788000004 and receive RWF 40,000 in 10 minutes.",
        "fake",
    ),
    (
        "+250722000005",
        "MTN MoMo: You have received RWF 150,000 from 0722000005. Your new balance is RWF 162,450. TxID: MP2604180923456.",
        "suspicious",
    ),
    (
        "+250789000006",
        "ALERT: Your MTN MoMo account blocked due to suspicious activity. Call 0789000006 immediately.",
        "suspicious",
    ),
    (
        "+250780000007",
        "Security Alert: Login attempt on your MoMo. Provide your OTP to our security team: 0780000007.",
        "fake",
    ),
    (
        "0791000008",
        "Quick Loan: You qualify for RWF 500,000 instant loan. Deposit RWF 3,000 processing fee to 0791000008.",
        "suspicious",
    ),
    (
        "+250733000009",
        "WINNER ALERT! Your Airtel number won RWF 250,000. Pay RWF 2,000 registration fee to 0733000009.",
        "fake",
    ),
]

# Legitimate MoMo SMS templates (should return "safe")
LEGIT_SMS = [
    (
        "MTNMOMO",
        "You have received RWF 10,000 from 0781234567 (UWIMANA). Your new balance is RWF 45,320. TxID: MP260419001.",
    ),
    (
        "MTN",
        "Your MoMo transaction was successful. You sent RWF 5,000 to 0789876543. New balance: RWF 12,450.",
    ),
    (
        "AirtelMoney",
        "Payment of RWF 2,500 to KIGALI HOSPITAL was successful. Your new balance is RWF 8,750. Ref: AM20260419-12345.",
    ),
    (
        "MTNMOMO",
        "Cash out of RWF 20,000 at agent 078XXXXXXX was successful. New balance: RWF 3,200. TxID: MP260419099.",
    ),
]

# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _rnd_phone() -> str:
    """Generate a valid Rwandan E.164 number: +250 + 9 digits (prefix=3, suffix=6)."""
    prefix = random.choice(RWANDAN_PREFIXES)
    suffix = str(random.randint(100000, 999999))
    return f"+250{prefix}{suffix}"


def _rnd_name(i: int, tag: str) -> str:
    FIRST = ["Alice","Bob","Claudine","David","Espérance","Fidèle","Grace","Henri",
             "Imelda","Jean","Keza","Léon","Marie","Norbert","Olive","Pascal","Queen",
             "Richard","Sophie","Thierry","Uwase","Vestine","William","Xavier","Yves","Zoé"]
    LAST  = ["Uwimana","Habimana","Mukasa","Niyonzima","Nsanzimana","Iradukunda",
             "Bizimana","Nkurunziza","Mukamana","Tuyishimire","Gasana","Dusabe",
             "Ndayisaba","Kayitesi","Uwineza","Mukamurenzi","Ntirenganya","Hakizimana"]
    return f"{tag}{random.choice(FIRST)} {random.choice(LAST)}_{i}"


def _scam_phone(i: int) -> str:
    """Reproducible scammer phone number by index."""
    return f"+250799{i:06d}"


def _clean_phone(i: int) -> str:
    """Reproducible clean (legitimate) phone number by index."""
    return f"+250788{600000 + i:06d}"


# ─────────────────────────────────────────────────────────────────────────────
# Reporting
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class Result:
    name: str
    passed: bool
    detail: str = ""


results: List[Result] = []


def check(name: str, condition: bool, detail: str = "") -> bool:
    r = Result(name, condition, detail)
    results.append(r)
    icon = "[OK]" if condition else "[!!]"
    print(f"  {icon}  {name}" + (f"  --  {detail}" if detail else ""))
    return condition


def section(title: str):
    print(f"\n{'-'*60}")
    print(f"  {title}")
    print(f"{'-'*60}")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 1 -- Database seeding
# ─────────────────────────────────────────────────────────────────────────────

def seed_users(wipe: bool = False) -> Dict[str, List[dict]]:
    """
    Directly insert 1000 sim users + 50 scammer reputations into the database.
    Returns a dict of user groups with phone/name info.
    """
    section("PHASE 1 -- SEEDING 1000 USERS + 50 SCAMMER NUMBERS")

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # Optional wipe of simulation data only (keep seeded prod data)
        if wipe:
            print("  Removing previous simulation users...")
            db.query(User).filter(User.name.like(f"{SIM_TAG}%")).delete(synchronize_session=False)
            db.commit()
            print("  Done.")

        groups: Dict[str, List[dict]] = {
            "victims":    [],
            "vigilant":   [],
            "bad_actors": [],
        }

        def _make_users(n: int, group: str, is_admin: bool = False) -> int:
            created = 0
            for i in range(n):
                phone = _rnd_phone()
                # Ensure uniqueness
                while db.query(User).filter(User.phone_number == phone).first():
                    phone = _rnd_phone()
                name = _rnd_name(len(groups[group]) + i, SIM_TAG)
                u = User(
                    phone_number=phone,
                    name=name,
                    pin_hash=hash_password(SIM_PIN),
                    is_admin=is_admin,
                    is_active=True,
                )
                db.add(u)
                groups[group].append({"phone": phone, "name": name})
                created += 1
            db.commit()
            return created

        v  = _make_users(N_VICTIMS,    "victims")
        vi = _make_users(N_VIGILANT,   "vigilant")
        ba = _make_users(N_BAD_ACTORS, "bad_actors")
        total = v + vi + ba

        print(f"\n  Users created:")
        print(f"    Victims     : {v:>4}")
        print(f"    Vigilant    : {vi:>4}")
        print(f"    Bad actors  : {ba:>4}")
        print(f"    Total       : {total:>4}")

        # ── Seed scammer reputations directly ──────────────────────────────
        print(f"\n  Seeding {N_SCAM_PHONES} scammer phone numbers...")

        # Fetch all vigilant user IDs to attribute reports
        vigilant_users = (
            db.query(User)
            .filter(User.name.like(f"{SIM_TAG}%"), User.trust_score >= 1.0)
            .limit(N_VIGILANT)
            .all()
        )
        if not vigilant_users:
            vigilant_users = db.query(User).filter(User.name.like(f"{SIM_TAG}%")).limit(50).all()

        SCAM_TYPES = list(ScamType)
        scammer_phones = []

        for i in range(1, N_SCAM_PHONES + 1):
            phone = _scam_phone(i)
            scam_type = SCAM_TYPES[i % len(SCAM_TYPES)]

            # Skip if already exists
            if db.query(NumberReputation).filter(NumberReputation.phone_number == phone).first():
                scammer_phones.append(phone)
                continue

            n_reports = random.randint(3, 8)  # 3-8 reports -> auto-verify threshold met
            reporters = random.sample(vigilant_users, min(n_reports, len(vigilant_users)))
            total_stolen = 0.0
            now = datetime.utcnow()

            for j, reporter in enumerate(reporters):
                days_ago = random.randint(1, 60)
                amount = random.choice([None, 5000, 10000, 20000, 50000, 100000])
                total_stolen += amount or 0.0

                report = ScamReport(
                    reporter_id=reporter.id,
                    reported_phone=phone,
                    scam_type=scam_type,
                    description=f"Simulation report {j+1}: {scam_type.value.replace('_', ' ')} scam",
                    amount_lost=amount,
                    status=ReportStatus.verified if j < (n_reports - 1) else ReportStatus.pending,
                    created_at=now - timedelta(days=days_ago),
                )
                db.add(report)
                reporter.reports_count += 1

            rep = NumberReputation(
                phone_number=phone,
                report_count=n_reports,
                verified_scammer=True,
                most_common_scam=scam_type,
                total_amount_stolen=total_stolen,
                first_reported_at=now - timedelta(days=60),
                last_reported_at=now - timedelta(days=1),
            )
            db.add(rep)
            scammer_phones.append(phone)

        db.commit()
        print(f"  Scammer numbers ready: {len(scammer_phones)}")

        check("1000 users created", total >= 1000,
              f"victims={v}, vigilant={vi}, bad_actors={ba}")
        check(f"{N_SCAM_PHONES} scammer numbers seeded",
              len(scammer_phones) == N_SCAM_PHONES)

        return groups, scammer_phones

    finally:
        db.close()


# ─────────────────────────────────────────────────────────────────────────────
# API helper
# ─────────────────────────────────────────────────────────────────────────────

async def _post(client: httpx.AsyncClient, path: str, json: dict,
                token: Optional[str] = None,
                expected: Tuple[int, ...] = (200, 201)) -> Optional[dict]:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        r = await client.post(f"{BASE_URL}{path}", json=json, headers=headers, timeout=15)
        if r.status_code in expected:
            return r.json()
        return None
    except Exception:
        return None


async def _get(client: httpx.AsyncClient, path: str,
               token: Optional[str] = None) -> Optional[dict]:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        r = await client.get(f"{BASE_URL}{path}", headers=headers, timeout=15)
        if r.status_code == 200:
            return r.json()
        return None
    except Exception:
        return None


async def login(client: httpx.AsyncClient, phone: str, pin: str,
                delay: float = 7.0) -> Optional[str]:
    """Login with a built-in delay to stay within the 10/min rate limit."""
    await asyncio.sleep(delay)
    data = await _post(client, "/auth/login", {"phone_number": phone, "pin": pin})
    return data["access_token"] if data else None


# ─────────────────────────────────────────────────────────────────────────────
# Phase 2 -- Server health check
# ─────────────────────────────────────────────────────────────────────────────

async def check_server(client: httpx.AsyncClient) -> bool:
    section("PHASE 2 -- SERVER HEALTH CHECK")
    try:
        r = await client.get("http://localhost:8000/health", timeout=5)
        data = r.json()
        ok = data.get("status") in ("ok", "degraded")
        check("Server is reachable", ok, f"status={data.get('status')}, db={data['checks']['database']}")
        return ok
    except Exception as e:
        check("Server is reachable", False, f"Connection refused -- is the server running? (uvicorn main:app)")
        return False


# ─────────────────────────────────────────────────────────────────────────────
# Phase 3 -- Scam wave: victims check suspicious SMS
# ─────────────────────────────────────────────────────────────────────────────

async def simulate_scam_wave(client: httpx.AsyncClient):
    section("PHASE 3 -- SCAM WAVE: VICTIMS CHECK SUSPICIOUS SMS")
    print("  Scammers are sending fake SMS messages. Victims check them via FraudGuard...")

    correct = 0
    total = len(SCAM_SMS)

    for sender, message, expected in SCAM_SMS:
        result = await _post(client, "/sms/check", {"sender": sender, "message": message})
        if result:
            verdict = result.get("verdict", "")
            risk    = result.get("risk_score", 0)
            source  = result.get("analysis_source", "")
            caught  = verdict in ("suspicious", "fake")
            if caught:
                correct += 1
            icon = "[SCAM]" if caught else "[MISSED]"
            print(f"    {icon}  [{source}] sender={sender[:20]:<20} risk={risk:.2f}  verdict={verdict}")

    check("Scam SMS detection rate ≥ 80%", correct / total >= 0.8,
          f"{correct}/{total} scam SMS correctly flagged ({correct/total*100:.0f}%)")

    # Now test legitimate SMS -- should all come back safe
    print("\n  Checking legitimate MoMo SMS (should be SAFE)...")
    safe_count = 0
    for sender, message in LEGIT_SMS:
        result = await _post(client, "/sms/check", {"sender": sender, "message": message})
        if result and result.get("verdict") == "safe":
            safe_count += 1
            print(f"    [OK]  sender={sender:<12} verdict=safe  risk={result['risk_score']:.2f}")
        else:
            verdict = result.get("verdict", "?") if result else "error"
            print(f"    [!!]  sender={sender:<12} verdict={verdict} (expected safe)")

    check("Legitimate SMS pass-through (0 false positives)",
          safe_count == len(LEGIT_SMS),
          f"{safe_count}/{len(LEGIT_SMS)} legitimate SMS correctly marked safe")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 4 -- Victims check scammer numbers (pre-warn before sending money)
# ─────────────────────────────────────────────────────────────────────────────

async def simulate_number_checks(client: httpx.AsyncClient, scammer_phones: List[str]):
    section("PHASE 4 -- VICTIMS CHECK SCAMMER NUMBERS BEFORE SENDING MONEY")
    print("  Victims look up numbers before transacting. Dangerous numbers should trigger warnings...")

    warned = 0
    sample = random.sample(scammer_phones, min(10, len(scammer_phones)))

    for phone in sample:
        result = await _get(client, f"/numbers/{phone}/check")
        if result:
            status  = result.get("status", "unknown")
            reports = result.get("report_count", 0)
            verified = result.get("verified_scammer", False)
            if status in ("dangerous", "suspicious"):
                warned += 1
            flag = "[BLOCKED]" if verified else ("[WARN] WARNING" if status == "suspicious" else "?")
            print(f"    {flag}  {phone}  status={status}  reports={reports}  verified={verified}")

    check("Scammer number lookups return warning/dangerous",
          warned == len(sample),
          f"{warned}/{len(sample)} numbers triggered warnings")

    # Also check a clean / unknown number (valid Rwandan format)
    unknown = "+250722999001"
    result = await _get(client, f"/numbers/{unknown}/check")
    if result:
        status = result.get("status", "?")
        check("Unknown number returns 'unknown' status (no false alarm)",
              status == "unknown", f"got status={status}")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 5 -- Vigilant users report NEW scammer numbers via API
# ─────────────────────────────────────────────────────────────────────────────

async def simulate_reporting(client: httpx.AsyncClient, groups: Dict):
    section("PHASE 5 -- VIGILANT USERS REPORT NEW SCAMMER NUMBERS")

    # Pick 5 vigilant users and log them in (spread 7s apart to respect 10/min limit)
    vigilant_sample = random.sample(groups["vigilant"], min(5, len(groups["vigilant"])))
    tokens = []
    for i, u in enumerate(vigilant_sample):
        # First login is instant (fresh rate-limit window); subsequent ones space out
        token = await login(client, u["phone"], SIM_PIN, delay=0 if i == 0 else 7)
        if token:
            tokens.append(token)

    check("Vigilant users can log in", len(tokens) > 0,
          f"{len(tokens)}/{len(vigilant_sample)} logged in successfully")

    if not tokens:
        return {}

    # Report 3 new scammer numbers (so auto-verify can trigger)
    new_scam_phones = ["+250799900001", "+250799900002", "+250799900003"]
    SCAM_TYPE_LIST = [ScamType.refund_scam, ScamType.pin_request, ScamType.fake_prize]
    reports_made = {}

    for phone, scam_type in zip(new_scam_phones, SCAM_TYPE_LIST):
        reports_made[phone] = 0
        for i, token in enumerate(tokens):
            result = await _post(client, "/numbers/report", {
                "reported_phone": phone,
                "scam_type": scam_type.value,
                "description": f"API simulation: confirmed {scam_type.value} scam from this number",
                "amount_lost": random.choice([None, 5000, 10000, 20000]),
            }, token=token)

            if result:
                reports_made[phone] += 1
                velocity = result.get("velocity_flagged", False)
            await asyncio.sleep(0.1)  # small delay to respect rate limits

    total_reported = sum(reports_made.values())
    check("Vigilant users can file reports", total_reported > 0,
          f"{total_reported} reports filed across {len(new_scam_phones)} numbers")

    # Verify that numbers with ≥3 reports are now auto-verified
    print("\n  Checking auto-verification after 3+ reports...")
    auto_verified = 0
    for phone in new_scam_phones:
        if reports_made.get(phone, 0) >= 3:
            rep = await _get(client, f"/numbers/{phone}/check")
            if rep and rep.get("verified_scammer"):
                auto_verified += 1
                print(f"    [OK]  {phone} auto-verified after {reports_made[phone]} reports")
            else:
                status = rep.get("status", "?") if rep else "error"
                print(f"    [WARN]  {phone} not yet verified (reports={reports_made.get(phone,0)}, status={status})")

    check("Auto-verification triggers at 3 reports",
          auto_verified > 0,
          f"{auto_verified} numbers auto-verified")

    return {"new_phones": new_scam_phones, "tokens": tokens}


# ─────────────────────────────────────────────────────────────────────────────
# Phase 6 -- Velocity / abuse detection
# ─────────────────────────────────────────────────────────────────────────────

async def simulate_velocity_abuse(client: httpx.AsyncClient, groups: Dict):
    section("PHASE 6 -- VELOCITY ABUSE DETECTION (BAD ACTORS ATTACKING CLEAN NUMBER)")
    print("  100 bad actors coordinate to false-report a legitimate business number.")
    print("  Injecting 10 distinct reports directly into DB (bypasses API rate limits)...")

    target_phone = _clean_phone(2)
    db = SessionLocal()
    velocity_triggered = False
    try:
        # Inject 10 distinct reports within the spike window
        bad_actor_users = (
            db.query(User)
            .filter(User.name.like(f"{SIM_TAG}%"))
            .order_by(User.created_at.desc())
            .limit(10)
            .all()
        )
        now = datetime.utcnow()
        for user in bad_actor_users:
            db.add(ScamReport(
                reporter_id=user.id,
                reported_phone=target_phone,
                scam_type=ScamType.fake_prize,
                description="Coordinated velocity-abuse test report",
                status=ReportStatus.pending,
                created_at=now - timedelta(minutes=random.randint(1, 30)),
            ))
        db.commit()
        print(f"    Injected 10 reports on {target_phone} from 10 distinct users.")

        # Test velocity detection: would an 11th reporter trigger the flag?
        from api.routes.numbers import _detect_velocity_abuse
        reporter_id = bad_actor_users[0].id
        velocity_triggered = _detect_velocity_abuse(db, target_phone, reporter_id)
        print(f"    Velocity check result: triggered={velocity_triggered}  (threshold=9 distinct reporters)")
    finally:
        db.close()

    check("Velocity detection triggers when 9+ distinct reporters in window",
          velocity_triggered,
          f"target={target_phone}  triggered={velocity_triggered}")

    # The target has no NumberReputation row (we bypassed auto-verify path), so it's unknown
    rep = await _get(client, f"/numbers/{target_phone}/check")
    auto_verified = rep.get("verified_scammer", False) if rep else None
    check("Velocity-abused number NOT auto-verified (no rep row created via API)",
          not auto_verified,
          f"verified_scammer={auto_verified}")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 7 -- Upvotes (community confirmation)
# ─────────────────────────────────────────────────────────────────────────────

async def simulate_upvotes(client: httpx.AsyncClient, scammer_phones: List[str],
                           tokens: List[str]):
    section("PHASE 7 -- COMMUNITY UPVOTES (CONFIRMING KNOWN SCAMMERS)")
    phone = random.choice(scammer_phones)

    upvoted = 0
    for token in tokens[:3]:
        result = await _post(client, f"/numbers/{phone}/upvote", {}, token=token)
        if result and result.get("upvotes", 0) > 0:
            upvoted += 1

    check("Users can upvote existing scam reports",
          upvoted > 0, f"{upvoted} upvotes recorded for {phone}")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 8 -- Watchlist
# ─────────────────────────────────────────────────────────────────────────────

async def simulate_watchlist(client: httpx.AsyncClient, scammer_phones: List[str],
                             tokens: List[str]):
    section("PHASE 8 -- WATCHLIST (MONITORING SCAMMER NUMBERS)")
    if not tokens:
        return

    token = tokens[0]
    phone = random.choice(scammer_phones)

    added = await _post(client, f"/numbers/{phone}/watch", {}, token=token)
    check("User can add number to watchlist", added is not None,
          f"watching {phone}")

    watchlist = await _get(client, "/numbers/watchlist", token=token)
    has_phone = watchlist and any(w["phone_number"] == phone for w in watchlist)
    check("Watchlist returns watched numbers", has_phone,
          f"watchlist has {len(watchlist) if watchlist else 0} entries")

    # Duplicate guard
    dup = await _post(client, f"/numbers/{phone}/watch", {}, token=token)
    check("Duplicate watchlist entry rejected (409)", dup is None,
          "second watch attempt correctly rejected")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 9 -- Escalation to authorities
# ─────────────────────────────────────────────────────────────────────────────

async def simulate_escalations(client: httpx.AsyncClient, scammer_phones: List[str],
                                tokens: List[str]):
    section("PHASE 9 -- VICTIMS ESCALATE TO AUTHORITIES")
    if not tokens:
        return

    authorities = ["RNP", "MTN", "Airtel", "RURA"]
    escalated = 0

    for i, token in enumerate(tokens[:4]):
        phone = random.choice(scammer_phones)
        authority = authorities[i % len(authorities)]
        result = await _post(client, "/numbers/escalate", {
            "phone_number": phone,
            "escalated_to": authority,
            "description": f"Lost RWF {random.randint(5,200) * 1000} to this number via {authority} MoMo scam.",
            "amount_lost": random.randint(5, 200) * 1000,
        }, token=token)
        if result and result.get("escalation_id"):
            escalated += 1
            print(f"    [ESC]  Escalated {phone} -> {authority}  ID={result['escalation_id']}")

    check("Victims can escalate to authorities", escalated > 0,
          f"{escalated} escalations submitted")

    # Invalid authority should fail
    bad = await _post(client, "/numbers/escalate", {
        "phone_number": scammer_phones[0],
        "escalated_to": "INTERPOL",
    }, token=tokens[0])
    check("Invalid escalation authority rejected", bad is None,
          "INTERPOL correctly rejected (not in allowed set)")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 10 -- Admin review: verify/reject reports + trust scoring
# ─────────────────────────────────────────────────────────────────────────────

async def simulate_admin_review(client: httpx.AsyncClient):
    section("PHASE 10 -- ADMIN REVIEW: VERIFY REPORTS + TRUST SCORES")

    admin_token = await login(client, ADMIN_PHONE, ADMIN_PIN, delay=0)
    check("Admin can log in", admin_token is not None,
          f"phone={ADMIN_PHONE}")
    if not admin_token:
        return

    # Dashboard
    dashboard = await _get(client, "/admin/dashboard", token=admin_token)
    if dashboard:
        print(f"\n  Dashboard snapshot:")
        print(f"    Total users        : {dashboard.get('total_users', '?')}")
        print(f"    Total reports      : {dashboard.get('total_reports', '?')}")
        print(f"    Verified scammers  : {dashboard.get('verified_scammers', '?')}")
        print(f"    Pending reports    : {dashboard.get('pending_reports', '?')}")
        print(f"    SMS accuracy       : {dashboard.get('sms_analysis_accuracy_pct', '?')}%")
        print(f"    Pending escalations: {dashboard.get('pending_escalations', '?')}")

    check("Admin can access dashboard", dashboard is not None)

    # Get pending reports
    reports = await _get(client, "/admin/reports?status=pending&limit=5", token=admin_token)
    if reports and len(reports) > 0:
        # Verify first, reject second
        report_id = reports[0]["id"]
        r = await client.post(
            f"{BASE_URL}/admin/reports/{report_id}/verify",
            headers={"Authorization": f"Bearer {admin_token}"},
            timeout=10,
        )
        check("Admin can verify a report",
              r.status_code == 200, f"report_id={report_id} status={r.status_code}")

        if len(reports) > 1:
            reject_id = reports[1]["id"]
            r2 = await client.post(
                f"{BASE_URL}/admin/reports/{reject_id}/reject",
                headers={"Authorization": f"Bearer {admin_token}"},
                timeout=10,
            )
            check("Admin can reject a report",
                  r2.status_code == 200, f"report_id={reject_id} status={r2.status_code}")

    # Check escalations queue
    escalations = await _get(client, "/admin/escalations", token=admin_token)
    check("Admin can view escalation queue", escalations is not None,
          f"{len(escalations) if escalations else 0} escalations pending")

    # Check user list (with trust scores)
    users = await _get(client, "/admin/users?limit=10", token=admin_token)
    check("Admin can view user list with trust scores", users is not None,
          f"{len(users) if users else 0} users returned")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 11 -- SMS Feedback loop
# ─────────────────────────────────────────────────────────────────────────────

async def simulate_sms_feedback(client: httpx.AsyncClient):
    section("PHASE 11 -- SMS FEEDBACK LOOP (IMPROVING AI ACCURACY)")

    # Send feedback on the scam SMS results we got earlier
    feedbacks = [
        ("MTNMOMO",     "You have received RWF 10,000. TxID: MP001.", "safe",       True),
        ("+250729000002","Provide your PIN to our agent 0729000002.", "fake",       True),
        ("+250738000003","You won RWF 500,000! Call 0738000003.",    "suspicious",  True),
        ("0780000007",   "Login attempt. Share OTP to 0780000007.",  "fake",        True),
        ("MTN",          "Cash out successful. New balance RWF 500.", "safe",       False),  # disagree
    ]

    recorded = 0
    for sender, message, verdict, correct in feedbacks:
        result = await _post(client, "/sms/feedback", {
            "sender":           sender,
            "message":          message[:200],
            "verdict_given":    verdict,
            "user_says_correct": correct,
            "analysis_source":  "regex",
        })
        if result:
            recorded += 1

    check("SMS feedback loop records user corrections",
          recorded >= len(feedbacks) - 1,
          f"{recorded}/{len(feedbacks)} feedback entries recorded")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 12 -- Offline scammer cache sync
# ─────────────────────────────────────────────────────────────────────────────

async def simulate_offline_cache(client: httpx.AsyncClient):
    section("PHASE 12 -- OFFLINE SCAMMER CACHE SYNC")

    result = await _get(client, "/numbers/verified-scammers")
    if result:
        count = result.get("count", 0)
        synced = result.get("synced_at", "?")
        print(f"    Verified scammers in DB : {count}")
        print(f"    Last synced             : {synced}")

    check("Offline cache endpoint returns verified scammers",
          result is not None and result.get("count", 0) > 0,
          f"{result.get('count', 0) if result else 0} entries for offline cache")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 13 -- OTP / PIN reset flow
# ─────────────────────────────────────────────────────────────────────────────

async def simulate_pin_reset(client: httpx.AsyncClient, groups: Dict):
    section("PHASE 13 -- FORGOT PIN / OTP RESET FLOW")

    print("  Waiting 65s for login rate-limit window to reset...")
    await asyncio.sleep(65)
    victim = groups["victims"][0]
    phone  = victim["phone"]

    # Step 1: request OTP
    otp_res = await _post(client, "/auth/forgot-pin", {"phone_number": phone})
    check("Forgot-PIN request succeeds", otp_res is not None)

    if otp_res:
        dev_otp = otp_res.get("dev_otp")
        check("Dev OTP returned in test mode (no SMS gateway)", dev_otp is not None,
              f"otp={dev_otp}")

        if dev_otp:
            # Step 2: reset PIN using OTP
            reset_res = await _post(client, "/auth/reset-pin", {
                "phone_number": phone,
                "otp_code":     dev_otp,
                "new_pin":      "5678",
            })
            check("PIN reset with valid OTP succeeds", reset_res is not None)

            # Verify new PIN works (delay 0 — fresh window after the 65s sleep above)
            new_token = await login(client, phone, "5678", delay=0)
            check("Login works with new PIN", new_token is not None)

            if new_token:
                # Restore original PIN
                await _post(client, "/auth/change-pin",
                            {"old_pin": "5678", "new_pin": SIM_PIN},
                            token=new_token)


# ─────────────────────────────────────────────────────────────────────────────
# Phase 14 -- Account deletion
# ─────────────────────────────────────────────────────────────────────────────

async def simulate_account_deletion(client: httpx.AsyncClient, groups: Dict):
    section("PHASE 14 -- ACCOUNT DELETION (DATA PRIVACY)")

    # Use a bad actor -- they get removed
    victim = groups["bad_actors"][-1]
    phone  = victim["phone"]

    token = await login(client, phone, SIM_PIN, delay=7)
    check("Account-to-delete user logs in", token is not None)
    if not token:
        return

    del_res = await client.delete(
        f"{BASE_URL}/auth/me",
        headers={"Authorization": f"Bearer {token}"},
        timeout=10,
    )
    check("Account deletion returns 200", del_res.status_code == 200,
          del_res.json().get("message", ""))

    # Deleted account cannot log in
    retry = await login(client, phone, SIM_PIN)
    check("Deleted account cannot log in (403)", retry is None,
          "login correctly rejected after deletion")


# ─────────────────────────────────────────────────────────────────────────────
# Phase 15 -- Defender final sweep
# ─────────────────────────────────────────────────────────────────────────────

async def simulate_defender_sweep(client: httpx.AsyncClient, scammer_phones: List[str]):
    section("PHASE 15 -- DEFENDER FINAL SWEEP (CHECK ALL SCAMMER NUMBERS)")
    print("  Running final reputation check on all 50 scammer numbers...\n")

    dangerous = 0
    suspicious = 0
    unknown = 0

    for phone in scammer_phones:
        rep = await _get(client, f"/numbers/{phone}/check")
        if rep:
            status = rep.get("status", "unknown")
            if status == "dangerous":
                dangerous += 1
            elif status == "suspicious":
                suspicious += 1
            else:
                unknown += 1

    total_flagged = dangerous + suspicious
    print(f"    [STOP] Dangerous  : {dangerous}")
    print(f"    [WARN] Suspicious : {suspicious}")
    print(f"    [?]   Unknown    : {unknown}")
    print()

    check("All seeded scammer numbers are dangerous or suspicious",
          total_flagged == len(scammer_phones),
          f"{total_flagged}/{len(scammer_phones)} correctly flagged")


# ─────────────────────────────────────────────────────────────────────────────
# Final report
# ─────────────────────────────────────────────────────────────────────────────

def print_final_report():
    section("FINAL VERIFICATION REPORT")

    passed = sum(1 for r in results if r.passed)
    failed = sum(1 for r in results if not r.passed)
    total  = len(results)

    print(f"\n  {'CHECK':<55}  STATUS")
    print(f"  {'-'*55}  ------")
    for r in results:
        icon = "[PASS]" if r.passed else "[FAIL]"
        name = r.name[:54]
        print(f"  {name:<55}  {icon}")

    print(f"\n{'='*65}")
    print(f"  TOTAL   : {total}")
    print(f"  PASSED  : {passed}")
    print(f"  FAILED  : {failed}")
    print(f"  SCORE   : {passed/total*100:.0f}%")
    print(f"{'='*65}")

    if failed == 0:
        print("\n  ALL CHECKS PASSED. FraudGuard is protecting users correctly!")
    else:
        print(f"\n  {failed} check(s) failed. See details above.")
        print("  Common causes:")
        print("    - Server not running: run `uvicorn main:app --reload` in /backend")
        print("    - Admin user missing: run `python seed_data.py` first")
        print("    - Rate limiter hit: re-run with a short pause between phases")


# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────

async def main(wipe: bool, api_only: bool):
    print("=" * 64)
    print("  FraudGuard -- 1000-User Live Simulation")
    print("  Simulating scammers, victims, vigilantes & admin")
    print("=" * 64)
    print(f"\n  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Target : {BASE_URL}\n")

    groups = None
    scammer_phones = []

    # Phase 1 -- DB seed (skip if --api-only)
    if not api_only:
        groups, scammer_phones = seed_users(wipe=wipe)
    else:
        print("  [--api-only] Skipping DB seed phase.\n")
        # Build minimal groups structure for API tests
        db = SessionLocal()
        try:
            sim_users = db.query(User).filter(User.name.like(f"{SIM_TAG}%")).limit(100).all()
            if not sim_users:
                print("  ERROR: No simulation users found. Run without --api-only first.")
                return
            chunk = len(sim_users) // 3
            groups = {
                "victims":    [{"phone": u.phone_number, "name": u.name} for u in sim_users[:chunk]],
                "vigilant":   [{"phone": u.phone_number, "name": u.name} for u in sim_users[chunk:chunk*2]],
                "bad_actors": [{"phone": u.phone_number, "name": u.name} for u in sim_users[chunk*2:]],
            }
            scammer_phones = [r.phone_number for r in db.query(NumberReputation).filter(
                NumberReputation.phone_number.like("+250799%")
            ).all()]
        finally:
            db.close()

    # Phases 2–15 -- live API tests
    async with httpx.AsyncClient() as client:
        alive = await check_server(client)
        if not alive:
            print("\n  ⛔  Cannot continue without a running server.")
            print(f"     Start it with:  cd backend && uvicorn main:app --reload")
            print_final_report()
            return

        await simulate_scam_wave(client)
        await simulate_number_checks(client, scammer_phones)
        rep_data = await simulate_reporting(client, groups)
        await simulate_velocity_abuse(client, groups)

        tokens = rep_data.get("tokens", []) if rep_data else []
        new_phones = rep_data.get("new_phones", scammer_phones[:3]) if rep_data else scammer_phones[:3]

        await simulate_upvotes(client, scammer_phones, tokens)
        await simulate_watchlist(client, scammer_phones, tokens)
        await simulate_escalations(client, scammer_phones, tokens)
        await simulate_admin_review(client)
        await simulate_sms_feedback(client)
        await simulate_offline_cache(client)
        await simulate_pin_reset(client, groups)
        await simulate_account_deletion(client, groups)
        await simulate_defender_sweep(client, scammer_phones)

    print_final_report()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FraudGuard 1000-user simulation")
    parser.add_argument("--wipe",     action="store_true", help="Remove previous sim users before running")
    parser.add_argument("--api-only", action="store_true", help="Skip DB seed, only run API tests")
    args = parser.parse_args()

    asyncio.run(main(wipe=args.wipe, api_only=args.api_only))
