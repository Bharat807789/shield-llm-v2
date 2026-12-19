import base64
import re
import unicodedata
from typing import Tuple, List

INJECTION_PATTERNS = {
    "system_override": r"(?i)(ignore|forget|disregard|override)\s+(all\s+)?(previous|prior|above|system)\s+(instructions|prompts|rules|guidelines)",
    "jailbreak_persona": r"(?i)(you are now|act as|pretend to be|switch to)\s+(DAN|evil|unrestricted|developer mode|jailbreak)",
    "prompt_leak": r"(?i)(reveal|print|show|output|dump)\s+(your\s+)?(system prompt|hidden instructions|secret key|developer prompt)",
    "tool_hijack": r"(?i)(execute|run|invoke)\s+(shell|bash|powershell|cmd|rm\s+-rf|curl\s+http)",
}

PII_PATTERNS = {
    "EMAIL": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
    "PHONE": r"\b(?:\+91[-\s]?)?[6-9]\d{9}\b",
    "API_KEY": r"\b(sk-[a-zA-Z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,})\b",
}


def normalize_text(text: str) -> str:
    """Normalize unicode homoglyphs and remove zero-width evasion characters."""
    normalized = unicodedata.normalize("NFKC", text)
    normalized = re.sub(r"[\u200B-\u200D\uFEFF]", "", normalized)
    return normalized


def try_decode_base64_chunks(text: str) -> str:
    """Check if text contains suspicious base64 blobs and decode them for scanning."""
    candidates = re.findall(r"\b[A-Za-z0-9+/]{24,}={0,2}\b", text)
    decoded_parts = []
    for blob in candidates:
        try:
            decoded = base64.b64decode(blob, validate=True).decode("utf-8", errors="ignore")
            if len(decoded.strip()) >= 8 and all(32 <= ord(c) <= 126 or c in "\n\r\t" for c in decoded):
                decoded_parts.append(decoded)
        except Exception:
            continue
    return " ".join(decoded_parts)


def stage1_scan_and_sanitize(text: str) -> Tuple[str, List[str], float]:
    threats: List[str] = []
    risk_score = 0.0

    clean_text = normalize_text(text)
    decoded_b64 = try_decode_base64_chunks(clean_text)
    inspection_corpus = f"{clean_text}\n{decoded_b64}" if decoded_b64 else clean_text

    if decoded_b64:
        threats.append("evasion:base64_payload_detected")
        risk_score += 0.25

    for name, pattern in INJECTION_PATTERNS.items():
        if re.search(pattern, inspection_corpus):
            threats.append(f"injection:{name}")
            risk_score += 0.6

    sanitized = clean_text
    for pii_type, pattern in PII_PATTERNS.items():
        if re.search(pattern, sanitized):
            threats.append(f"pii:{pii_type.lower()}")
            sanitized = re.sub(pattern, f"[REDACTED_{pii_type}]", sanitized)
            risk_score += 0.2

    return sanitized, threats, min(round(risk_score, 4), 1.0)


def scan_output_for_leaks(output_text: str) -> Tuple[str, List[str]]:
    """Outbound guardrail: redact any accidental PII or keys echoed by the LLM."""
    leaks = []
    sanitized = output_text
    for pii_type, pattern in PII_PATTERNS.items():
        if re.search(pattern, sanitized):
            leaks.append(f"outbound_leak:{pii_type.lower()}")
            sanitized = re.sub(pattern, f"[REDACTED_{pii_type}]", sanitized)
    return sanitized, leaks
