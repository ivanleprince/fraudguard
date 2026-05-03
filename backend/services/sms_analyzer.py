"""
Analyzes an SMS to determine if it's a real MoMo notification or a fake/spoofed one.

Two-stage analysis:
  1. Fast regex pre-filter — always runs, zero latency, zero cost.
  2. Claude AI consultation — runs only when the regex result is ambiguous
     (risk score in the CLAUDE_CONSULT range defined in config). This catches
     novel scam patterns the regex hasn't seen.
"""
import json
import re
from typing import Optional

from loguru import logger

from core.config import settings

# ---------------------------------------------------------------------------
# Sender / pattern tables
# ---------------------------------------------------------------------------

REAL_SENDERS = {
    "MTN", "MTNMOMO", "MTN MoMo", "MTN Rwanda",
    "Airtel", "AirtelMoney", "Airtel Money", "AIRTEL",
}

REAL_MOMO_PATTERNS = [
    r"you have received \d+",
    r"your new balance is",
    r"transaction id[:\s]",
    r"txid[:\s]",
    r"cash out.*successful",
    r"you sent \d+.*rwf",
    r"payment of \d+.*rwf.*successful",
    r"your momo.*balance",
]

SCAM_PATTERNS = [
    (r"\b(pin|otp|password|code|secret)\b.{0,40}\b(send|share|give|provide|enter)\b", 0.45, "pin_request"),
    (r"\b(send|share|give|provide|enter)\b.{0,40}\b(pin|otp|password|code|secret)\b", 0.45, "pin_request"),
    (r"\b(won|winner|prize|lottery|reward|lucky|congratulations)\b", 0.30, "fake_prize"),
    (r"\b(urgent|urgently|immediately|hurry|rush|act now|quickly|within \d+ (min|hour))\b", 0.15, "urgency"),
    (r"\b(mistake|error|wrong|sent by accident|sent accidentally)\b.{0,60}\b(reverse|send back|return)\b", 0.40, "refund_scam"),
    (r"\b(agent|customer\s*care|support|help\s*desk|technician)\b", 0.15, "fake_agent"),
    (r"\b(suspended|blocked|deactivated|expire|expired)\b.{0,40}\b(account|wallet|sim|number)\b", 0.20, "account_threat"),
    (r"call\s*(back|us|now)?\s*\+?[\d\s\-]{7,}", 0.20, "suspicious_callback"),
    (r"\b(verify|confirm|validate)\b.{0,40}\b(pin|otp|account|identity)\b", 0.25, "fake_verification"),
]

INDICATOR_LABELS = {
    "pin_request": "It is asking for your PIN or OTP — legitimate services NEVER ask for this.",
    "refund_scam": "It mentions a 'mistake' and asks you to send money back — this is the most common MoMo scam.",
    "fake_prize": "It claims you won a prize — a common trick to get your personal details.",
    "urgency": "It creates urgency to pressure you into acting without thinking.",
    "fake_agent": "It impersonates an MTN/Airtel agent.",
    "account_threat": "It threatens to block/suspend your account to scare you.",
    "suspicious_callback": "It asks you to call back a number.",
    "fake_verification": "It asks you to verify your account or identity.",
}


# ---------------------------------------------------------------------------
# Regex analysis (stage 1)
# ---------------------------------------------------------------------------

def _regex_analysis(sender: str, message: str) -> dict:
    msg = message.lower().strip()
    sender_clean = sender.strip()

    is_real_sender = sender_clean in REAL_SENDERS
    sender_is_phone = bool(re.match(r"^\+?[\d\s\-]{7,}$", sender_clean))

    if sender_is_phone:
        sender_score = 0.35
    elif not is_real_sender:
        sender_score = 0.20
    else:
        sender_score = 0.0

    real_matches = sum(1 for p in REAL_MOMO_PATTERNS if re.search(p, msg))
    legit_discount = min(real_matches * 0.08, 0.25)

    indicators = []
    scam_score = 0.0
    for pattern, weight, label in SCAM_PATTERNS:
        if re.search(pattern, msg, re.IGNORECASE):
            indicators.append(label)
            scam_score += weight

    risk_score = max(0.0, min(sender_score + scam_score - legit_discount, 1.0))

    return {
        "is_real_sender": is_real_sender,
        "sender_is_phone_number": sender_is_phone,
        "risk_score": round(risk_score, 3),
        "indicators": indicators,
        "real_pattern_matches": real_matches,
        "source": "regex",
    }


# ---------------------------------------------------------------------------
# Claude AI analysis (stage 2 — consulted for ambiguous cases)
# ---------------------------------------------------------------------------

def _claude_analysis(sender: str, message: str, regex_result: dict) -> Optional[dict]:
    if not settings.CLAUDE_API_KEY:
        return None

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=settings.CLAUDE_API_KEY)

        prompt = f"""You are a fraud detection expert specializing in Rwandan mobile money (MoMo) scams.

Analyze the SMS below and return a JSON object. No explanation outside the JSON.

Sender: {sender}
Message: {message}

Regex pre-analysis found these indicators: {regex_result['indicators']}
Regex risk score: {regex_result['risk_score']}

Return exactly this JSON structure:
{{
  "verdict": "<safe|suspicious|fake>",
  "risk_score": <float 0.0-1.0>,
  "indicators": ["<list of fraud signals you detected>"],
  "explanation": "<one or two plain-English sentences for a Rwandan mobile user>"
}}

Rules:
- "safe" = risk_score < 0.30
- "suspicious" = 0.30 <= risk_score < 0.65
- "fake" = risk_score >= 0.65
- Legitimate MoMo SMS never ask for PINs, OTPs, or to send money back
- Spoofed sender IDs (phone numbers instead of brand names) are a strong signal"""

        response = client.messages.create(
            model=settings.CLAUDE_MODEL,
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}],
        )

        raw = response.content[0].text.strip()
        # Strip markdown code fences if present
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        parsed = json.loads(raw)
        parsed["source"] = "claude"
        return parsed

    except Exception as exc:
        logger.warning(f"Claude SMS analysis failed: {exc}")
        return None


# ---------------------------------------------------------------------------
# Verdict / explanation builders
# ---------------------------------------------------------------------------

def _verdict_from_score(score: float) -> str:
    if score >= 0.65:
        return "fake"
    if score >= 0.30:
        return "suspicious"
    return "safe"


def _build_explanation(verdict: str, is_real_sender: bool, sender_is_phone: bool,
                       indicators: list, real_matches: int) -> str:
    if verdict == "safe":
        return "This SMS appears to be a genuine MoMo notification. Always verify your balance in the app."

    parts = []
    if sender_is_phone:
        parts.append("The sender is a phone number, not an official MTN/Airtel ID — real MoMo SMS never come from phone numbers.")
    elif not is_real_sender:
        parts.append("The sender ID does not match official MTN Rwanda or Airtel Rwanda identifiers.")

    for ind in indicators:
        if ind in INDICATOR_LABELS:
            parts.append(INDICATOR_LABELS[ind])

    suffix = " Do NOT send any money or share any information." if verdict == "fake" else " Be careful before taking any action."
    prefix = "⚠️ This SMS is likely FAKE. " if verdict == "fake" else "⚠️ This SMS looks suspicious. "
    return prefix + " ".join(parts) + suffix


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def analyze_sms(sender: str, message: str) -> dict:
    """
    Returns:
      is_real_sender: bool
      sender_is_phone_number: bool
      risk_score: float 0–1
      indicators: list[str]
      verdict: "safe" | "suspicious" | "fake"
      explanation: str
      analysis_source: "regex" | "claude" | "regex+claude"
    """
    regex = _regex_analysis(sender, message)
    low = settings.CLAUDE_CONSULT_LOW
    high = settings.CLAUDE_CONSULT_HIGH

    claude = None
    if low <= regex["risk_score"] <= high:
        claude = _claude_analysis(sender, message, regex)

    if claude:
        risk_score = round((regex["risk_score"] + claude["risk_score"]) / 2, 3)
        indicators = list(dict.fromkeys(regex["indicators"] + claude.get("indicators", [])))
        verdict = _verdict_from_score(risk_score)
        explanation = claude.get("explanation") or _build_explanation(
            verdict, regex["is_real_sender"], regex["sender_is_phone_number"], indicators, regex["real_pattern_matches"]
        )
        source = "regex+claude"
    else:
        risk_score = regex["risk_score"]
        indicators = regex["indicators"]
        verdict = _verdict_from_score(risk_score)
        explanation = _build_explanation(
            verdict, regex["is_real_sender"], regex["sender_is_phone_number"], indicators, regex["real_pattern_matches"]
        )
        source = "regex"

    return {
        "is_real_sender": regex["is_real_sender"],
        "sender_is_phone_number": regex["sender_is_phone_number"],
        "risk_score": risk_score,
        "verdict": verdict,
        "indicators": indicators,
        "explanation": explanation,
        "analysis_source": source,
    }
