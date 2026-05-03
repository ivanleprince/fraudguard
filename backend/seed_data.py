"""
FraudGuard Production Seed Script
==================================
Populates the database with realistic Rwandan MoMo fraud data:
  - Admin + regular test users
  - Scam phone numbers with multiple verified reports
  - Diverse scam types and realistic SMS content
  - Watchlist entries
  - NumberReputation records

Usage:
    cd backend
    python seed_data.py              # seed everything
    python seed_data.py --clear      # wipe and re-seed
    python seed_data.py --users-only # seed only users
"""

import argparse
import sys
import os
from datetime import datetime, timedelta
import random

# Make sure the backend package is importable when run directly
sys.path.insert(0, os.path.dirname(__file__))

from db.database import SessionLocal, Base, engine
from models.app import User, ScamReport, NumberReputation, Watchlist, ScamType, ReportStatus
from core.security import hash_password


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _dt(days_ago: float, hours_ago: float = 0) -> datetime:
    return datetime.utcnow() - timedelta(days=days_ago, hours=hours_ago)


def _rnd_rwandan(prefix: str) -> str:
    """Return a random Rwandan number with the given prefix."""
    return f"+250{prefix}{random.randint(1000000, 9999999)}"


# ---------------------------------------------------------------------------
# Dataset definitions
# ---------------------------------------------------------------------------

USERS = [
    # (phone, name, pin, is_admin)
    ("+250788100001", "Alice Uwimana",    "1234", True),   # admin
    ("+250788100002", "Bob Habimana",     "1234", False),
    ("+250788100003", "Claudine Mukasa",  "1234", False),
    ("+250788100004", "David Niyonzima",  "1234", False),
    ("+250788100005", "Espérance Uwase",  "1234", False),
    ("+250788100006", "Fidèle Nsanzimana","1234", False),
    ("+250788100007", "Grace Iradukunda", "1234", False),
    ("+250788100008", "Henri Bizimana",   "1234", False),
]

# Each scammer entry:
#   phone, scam_type, verified, reports (list of dicts)
#   Each report dict: reporter_index, days_ago, description, sms_content, amount_lost, status
SCAMMERS = [
    # -----------------------------------------------------------------------
    # 1. High-volume refund scammer — verified
    # -----------------------------------------------------------------------
    {
        "phone": "+250781000111",
        "scam_type": ScamType.refund_scam,
        "verified": True,
        "reports": [
            {
                "reporter": 1,
                "days_ago": 12,
                "description": "He sent me a fake 'I sent by mistake' message then kept calling asking me to reverse RWF 50,000.",
                "sms_content": "Muraho. Nakohereje amafaranga ku nkosa. Ndagusaba wongerere RWF 50,000 kuri +250781000111. Murakoze.",
                "amount_lost": 50000.0,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 2,
                "days_ago": 9,
                "description": "Same trick. Claimed to have sent money by mistake and pressured me to return it.",
                "sms_content": "Dear Customer, I accidentally transferred RWF 30,000 to your account. Please send it back to 0781000111. Urgent!",
                "amount_lost": 30000.0,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 3,
                "days_ago": 5,
                "description": "Third time reporting this number. Tried the same refund scam on my mother.",
                "sms_content": "Mana wanjye! Nakohereje RWF 20,000 ku nkosa. Baba wasubize kuri 0781000111. Ndagusaba cyane.",
                "amount_lost": 20000.0,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 4,
                "days_ago": 2,
                "description": "Sent a message in Kinyarwanda pretending to be a family member who sent money by mistake.",
                "sms_content": "Muraho murumuna wanjye. Natewe ikibazo nakohereje amafaranga ku nkosa. Subiza RWF 15,000 kuri 0781000111.",
                "amount_lost": 15000.0,
                "status": ReportStatus.pending,
            },
        ],
    },

    # -----------------------------------------------------------------------
    # 2. PIN/OTP harvester — verified
    # -----------------------------------------------------------------------
    {
        "phone": "+250729000222",
        "scam_type": ScamType.pin_request,
        "verified": True,
        "reports": [
            {
                "reporter": 1,
                "days_ago": 20,
                "description": "Received SMS asking for MoMo PIN to 'verify' my account. Almost fell for it.",
                "sms_content": "MTN Rwanda: Your MoMo account has been flagged for suspicious activity. Please provide your 5-digit PIN to verify your identity: Call 0729000222.",
                "amount_lost": None,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 5,
                "days_ago": 16,
                "description": "They sent me an SMS claiming my account would be suspended unless I shared my PIN.",
                "sms_content": "URGENT: Your MTN MoMo account will be suspended in 24 hours. To avoid suspension share your PIN with our agent at 0729000222 immediately.",
                "amount_lost": None,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 6,
                "days_ago": 11,
                "description": "Got a text saying I had a pending deposit but needed OTP to 'release' it. Lost RWF 80,000.",
                "sms_content": "Congratulations! You have a pending deposit of RWF 80,000 from a benefactor. To release funds, provide your MoMo OTP to 0729000222.",
                "amount_lost": 80000.0,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 2,
                "days_ago": 6,
                "description": "Impersonated MTN customer care, asked for PIN for 'account upgrade'.",
                "sms_content": "Dear MTN subscriber, your account is eligible for a free upgrade. Our agent will call you. Please have your MoMo PIN ready. -MTN Support 0729000222",
                "amount_lost": None,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 7,
                "days_ago": 1,
                "description": "New wave of PIN request messages from same number in different disguise.",
                "sms_content": "Airtel Rwanda: Security alert on your Airtel Money account. Call 0729000222 within 1 hour with your PIN to secure your funds.",
                "amount_lost": None,
                "status": ReportStatus.pending,
            },
        ],
    },

    # -----------------------------------------------------------------------
    # 3. Fake lottery / prize scam — verified
    # -----------------------------------------------------------------------
    {
        "phone": "+250738000333",
        "scam_type": ScamType.fake_prize,
        "verified": True,
        "reports": [
            {
                "reporter": 3,
                "days_ago": 30,
                "description": "Told me I won RWF 500,000 in an MTN promotion. Asked for 'processing fee' of RWF 10,000 first.",
                "sms_content": "CONGRATULATIONS! Your MTN number has been selected as a LUCKY WINNER of RWF 500,000 in the MTN 30th Anniversary Promotion! Call 0738000333 to claim your prize NOW!",
                "amount_lost": 10000.0,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 4,
                "days_ago": 25,
                "description": "Won an iPhone in a fake Airtel draw. Had to pay a 'customs fee' to receive it.",
                "sms_content": "Dear Airtel Customer, You are the WINNER of an iPhone 15 in our monthly loyalty draw! To receive your prize, send RWF 5,000 processing fee to 0738000333. Hurry — claim expires in 2 hours!",
                "amount_lost": 5000.0,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 5,
                "days_ago": 18,
                "description": "Fake World Cup promotion. They asked me to send RWF 25,000 to collect 'World Cup tickets'.",
                "sms_content": "Lucky Winner! Your number won 2 FIFA World Cup tickets worth $500 each in the MTN/FIFA draw. Contact 0738000333 and pay RWF 25,000 delivery fee to receive your tickets!",
                "amount_lost": 25000.0,
                "status": ReportStatus.verified,
            },
        ],
    },

    # -----------------------------------------------------------------------
    # 4. Fake MTN agent — verified
    # -----------------------------------------------------------------------
    {
        "phone": "+250788000444",
        "scam_type": ScamType.fake_agent,
        "verified": True,
        "reports": [
            {
                "reporter": 1,
                "days_ago": 45,
                "description": "Posed as MTN agent offering to double my MoMo balance as part of a beta program.",
                "sms_content": "Hello, I am Patrick from MTN Rwanda Customer Experience team. We are piloting a balance-doubling program. Send RWF 20,000 to 0788000444 and receive RWF 40,000 in return within 10 minutes. Limited slots!",
                "amount_lost": 20000.0,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 6,
                "days_ago": 38,
                "description": "Claimed to be an MTN technician fixing my SIM. Asked me to dial a USSD code that transferred money.",
                "sms_content": "MTN Technical Team: Your SIM needs to be refreshed. Dial *182*1*0788000444*20000# to complete network recalibration. This is free of charge.",
                "amount_lost": 20000.0,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 7,
                "days_ago": 29,
                "description": "Fake MTN agent called saying my account has extra credit to claim. Needed to 'verify' by sending money first.",
                "sms_content": "Dear MTN VIP Customer, you have unclaimed bonus credit of RWF 35,000 expiring today. Call our agent on 0788000444 and send RWF 1,000 verification fee to release the bonus.",
                "amount_lost": 1000.0,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 2,
                "days_ago": 14,
                "description": "Offered SIM upgrade with free airtime. Needed personal details and a 'verification payment'.",
                "sms_content": "MTN Rwanda is upgrading select accounts to MTN VIP Gold. You qualify! Call 0788000444 for your free 10GB data + RWF 5,000 airtime. A small verification fee of RWF 500 applies.",
                "amount_lost": 500.0,
                "status": ReportStatus.verified,
            },
        ],
    },

    # -----------------------------------------------------------------------
    # 5. Fake MoMo credit notification — verified
    # -----------------------------------------------------------------------
    {
        "phone": "+250722000555",
        "scam_type": ScamType.fake_momo_credit,
        "verified": True,
        "reports": [
            {
                "reporter": 3,
                "days_ago": 8,
                "description": "Received a fake 'you received money' SMS. Sent goods to the buyer before verifying my real balance.",
                "sms_content": "MTN MoMo: You have received RWF 150,000 from 0722000555 (Jean Paul). Your new balance is RWF 162,450. TxID: MP2604180923456.",
                "amount_lost": 150000.0,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 5,
                "days_ago": 4,
                "description": "Fake credit SMS with a convincing transaction ID. Sent merchandise worth 90k before catching on.",
                "sms_content": "Airtel Money: RWF 90,000 has been credited to your account from 0722000555. Balance: RWF 91,500. Ref: AM20260418-77231.",
                "amount_lost": 90000.0,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 4,
                "days_ago": 1,
                "description": "Spoofed sender ID made it look like a real MTN message.",
                "sms_content": "MTN MoMo: You have received RWF 50,000 from 0722000555 (IRADUKUNDA). New balance: RWF 54,320. TxID: MOMO260419002345.",
                "amount_lost": 50000.0,
                "status": ReportStatus.pending,
            },
        ],
    },

    # -----------------------------------------------------------------------
    # 6. Account threat / fake error — verified
    # -----------------------------------------------------------------------
    {
        "phone": "+250789000666",
        "scam_type": ScamType.fake_error,
        "verified": True,
        "reports": [
            {
                "reporter": 6,
                "days_ago": 22,
                "description": "SMS said my MoMo account was blocked due to 'unusual activity'. Needed to call and verify.",
                "sms_content": "ALERT: Your MTN MoMo account has been temporarily blocked due to suspicious activity detected on 2026-04-01. Call 0789000666 immediately to restore access before permanent suspension.",
                "amount_lost": None,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 7,
                "days_ago": 15,
                "description": "Received warning about account expiry unless I 'reactivated' by sending money.",
                "sms_content": "Final Notice: Your MTN MoMo wallet is set to EXPIRE and all funds will be frozen unless you complete account reactivation. Send RWF 500 to 0789000666 NOW to keep your account active.",
                "amount_lost": 500.0,
                "status": ReportStatus.verified,
            },
            {
                "reporter": 1,
                "days_ago": 7,
                "description": "They said there was a 'system error' that overpaid me and I must return the excess.",
                "sms_content": "MTN System Notification: Due to a technical error, RWF 200,000 has been added to your account. This must be refunded within 2 hours to avoid legal action. Call 0789000666.",
                "amount_lost": 200000.0,
                "status": ReportStatus.verified,
            },
        ],
    },

    # -----------------------------------------------------------------------
    # 7. Suspicious — pending review (lower report count)
    # -----------------------------------------------------------------------
    {
        "phone": "+250780000777",
        "scam_type": ScamType.refund_scam,
        "verified": False,
        "reports": [
            {
                "reporter": 2,
                "days_ago": 3,
                "description": "Received message saying money was sent to me by mistake, asking to return it.",
                "sms_content": "Muraho, nakohereje amafaranga ku nkosa kuri konti yawe. Ndagusaba wosubize RWF 10,000 kuri 0780000777. Murakoze.",
                "amount_lost": None,
                "status": ReportStatus.pending,
            },
            {
                "reporter": 3,
                "days_ago": 1,
                "description": "Same number, same trick. Tried it on my neighbour.",
                "sms_content": "Dear friend, I made a wrong transfer of RWF 10,000 to your MoMo. Please return it to 0780000777 ASAP. God bless you.",
                "amount_lost": None,
                "status": ReportStatus.pending,
            },
        ],
    },

    # -----------------------------------------------------------------------
    # 8. Suspicious PIN request — pending
    # -----------------------------------------------------------------------
    {
        "phone": "+250791000888",
        "scam_type": ScamType.pin_request,
        "verified": False,
        "reports": [
            {
                "reporter": 4,
                "days_ago": 1,
                "description": "Asked for my OTP code saying there was a 'login attempt' on my account.",
                "sms_content": "Security Alert: A login attempt was made on your MTN MoMo from an unknown device. To cancel this transaction, provide your OTP to our security team: 0791000888.",
                "amount_lost": None,
                "status": ReportStatus.pending,
            },
        ],
    },

    # -----------------------------------------------------------------------
    # 9. Fake prize — one report, pending
    # -----------------------------------------------------------------------
    {
        "phone": "+250733000999",
        "scam_type": ScamType.fake_prize,
        "verified": False,
        "reports": [
            {
                "reporter": 5,
                "days_ago": 2,
                "description": "Told me I won in an Airtel draw but must pay a registration fee to claim.",
                "sms_content": "WINNER ALERT! Your Airtel number has won RWF 250,000 in the Airtel Platinum Loyalty Draw! To claim your prize, call 0733000999 and pay a registration fee of RWF 2,000.",
                "amount_lost": 2000.0,
                "status": ReportStatus.pending,
            },
        ],
    },

    # -----------------------------------------------------------------------
    # 10. Other / unknown — multiple pending reports
    # -----------------------------------------------------------------------
    {
        "phone": "+250721000100",
        "scam_type": ScamType.other,
        "verified": False,
        "reports": [
            {
                "reporter": 6,
                "days_ago": 6,
                "description": "Called pretending to be from a micro-loan company offering quick loans. Never delivered the loan after taking 'processing fee'.",
                "sms_content": "Quick Loan Alert! You qualify for a RWF 500,000 instant loan from EasyCredit Rwanda. Call 0721000100 and deposit RWF 3,000 processing fee to receive your loan in 30 minutes.",
                "amount_lost": 3000.0,
                "status": ReportStatus.pending,
            },
            {
                "reporter": 7,
                "days_ago": 4,
                "description": "Same number offering a 'government subsidy' for farmers. Collected a fee then disappeared.",
                "sms_content": "MINAGRI Notice: You have been selected to receive a Government Agricultural Subsidy of RWF 100,000. Call 0721000100 and pay RWF 1,000 registration fee to receive your subsidy.",
                "amount_lost": 1000.0,
                "status": ReportStatus.pending,
            },
            {
                "reporter": 1,
                "days_ago": 2,
                "description": "Now claiming to offer jobs abroad and asking for 'visa processing fees'.",
                "sms_content": "JOB OPPORTUNITY: Urgently seeking 20 workers for Qatar. Salary USD 1,200/month. MoMo visa processing fee: RWF 15,000. Apply now: 0721000100. Limited slots!",
                "amount_lost": 15000.0,
                "status": ReportStatus.pending,
            },
        ],
    },
]

# Watchlist: (user_index, scammer_phone)
WATCHLIST = [
    (1, "+250781000111"),
    (1, "+250729000222"),
    (2, "+250738000333"),
    (2, "+250788000444"),
    (3, "+250722000555"),
    (3, "+250789000666"),
    (4, "+250781000111"),
    (5, "+250729000222"),
    (6, "+250733000999"),
    (7, "+250721000100"),
]


# ---------------------------------------------------------------------------
# Seeding logic
# ---------------------------------------------------------------------------

def clear_data(db):
    print("Clearing existing data...")
    db.query(Watchlist).delete()
    db.query(NumberReputation).delete()
    db.query(ScamReport).delete()
    db.query(User).delete()
    db.commit()
    print("  Done.")


def seed_users(db) -> list:
    print("Seeding users...")
    users = []
    for phone, name, pin, is_admin in USERS:
        existing = db.query(User).filter(User.phone_number == phone).first()
        if existing:
            users.append(existing)
            print(f"  Skipping existing user {phone}")
            continue
        u = User(
            phone_number=phone,
            name=name,
            pin_hash=hash_password(pin),
            is_admin=is_admin,
            is_active=True,
        )
        db.add(u)
        users.append(u)
        role = "ADMIN" if is_admin else "user"
        print(f"  + {name} ({phone}) [{role}]")
    db.commit()
    for u in users:
        db.refresh(u)
    return users


def seed_scammers(db, users: list):
    print("Seeding scam reports and reputations...")
    for entry in SCAMMERS:
        phone = entry["phone"]
        reports_data = entry["reports"]

        # Build reports
        non_rejected = [r for r in reports_data if r["status"] != ReportStatus.rejected]
        report_count = len(non_rejected)
        total_stolen = sum(r["amount_lost"] or 0.0 for r in reports_data)
        first_dt = _dt(max(r["days_ago"] for r in reports_data))
        last_dt  = _dt(min(r["days_ago"] for r in reports_data))

        # NumberReputation
        existing_rep = db.query(NumberReputation).filter(
            NumberReputation.phone_number == phone
        ).first()
        if not existing_rep:
            rep = NumberReputation(
                phone_number=phone,
                report_count=report_count,
                verified_scammer=entry["verified"],
                most_common_scam=entry["scam_type"],
                total_amount_stolen=total_stolen,
                first_reported_at=first_dt,
                last_reported_at=last_dt,
            )
            db.add(rep)

        # ScamReports
        added = 0
        for r in reports_data:
            reporter = users[r["reporter"]]
            report = ScamReport(
                reporter_id=reporter.id,
                reported_phone=phone,
                scam_type=entry["scam_type"],
                description=r["description"],
                sms_content=r["sms_content"],
                amount_lost=r["amount_lost"],
                status=r["status"],
                created_at=_dt(r["days_ago"]),  # override server_default for realistic history
            )
            db.add(report)
            added += 1

            # Increment reporter's count
            if r["status"] != ReportStatus.rejected:
                reporter.reports_count += 1

        status_label = "VERIFIED" if entry["verified"] else "suspicious"
        print(f"  + {phone} | {entry['scam_type'].value} | {added} reports [{status_label}]")

    db.commit()


def seed_watchlist(db, users: list):
    print("Seeding watchlist entries...")
    phone_to_users = {}
    for user_idx, phone in WATCHLIST:
        u = users[user_idx]
        existing = db.query(Watchlist).filter(
            Watchlist.user_id == u.id,
            Watchlist.phone_number == phone,
        ).first()
        if existing:
            continue
        db.add(Watchlist(user_id=u.id, phone_number=phone))
        print(f"  + {u.name} watching {phone}")
    db.commit()


def run(clear: bool = False, users_only: bool = False):
    db = SessionLocal()
    try:
        # Ensure tables exist
        Base.metadata.create_all(bind=engine)

        if clear:
            clear_data(db)

        users = seed_users(db)

        if not users_only:
            seed_scammers(db, users)
            seed_watchlist(db, users)

        print("\nSeed complete.")
        print("  Admin login  : phone=+250788100001  PIN=1234")
        print("  Regular user : phone=+250788100002  PIN=1234")
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed FraudGuard database with production data.")
    parser.add_argument("--clear",      action="store_true", help="Wipe all data before seeding")
    parser.add_argument("--users-only", action="store_true", help="Seed only user accounts")
    args = parser.parse_args()

    run(clear=args.clear, users_only=args.users_only)
