"""
sentiment.py — Urgency hint using VADER + emoji signals + priority keywords.

Displayed as a *suggestion* to staff only — not an automated decision.
VADER is chosen because:
  - Pure Python, no model download required
  - Lightweight (< 2 MB), runs fine on Raspberry Pi 5
  - No GPU or transformers needed

Urgency is computed in THREE layers and the highest wins:

  Layer 1 — VADER compound score:
      compound <= -0.5  →  High
      compound <= -0.1  →  Medium
      compound >  -0.1  →  Low

  Layer 2 — Priority keywords (domain-specific):
      Any match from HIGH_KEYWORDS  →  force at least High
      Any match from MED_KEYWORDS   →  force at least Medium

  Layer 3 — Emoji signals in the complaint text:
      Any HIGH_EMOJIS found         →  force at least High
      Any MEDIUM_EMOJIS found       →  force at least Medium

Final urgency = max(layer1, layer2, layer3)
"""

import re

try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    _analyzer = SentimentIntensityAnalyzer()
    VADER_AVAILABLE = True
except ImportError:
    _analyzer = None
    VADER_AVAILABLE = False


# ── Urgency rank (higher = more urgent) ──────────────────────────────────────
_RANK = {"Low": 1, "Medium": 2, "High": 3, "Unknown": 0}
_RANK_REV = {v: k for k, v in _RANK.items()}


# ── Layer 2: Priority keywords ────────────────────────────────────────────────
# Words that signal a critical or time-sensitive complaint.
# Matched case-insensitively as whole words (word boundaries).

HIGH_KEYWORDS: set[str] = {
    # Financial / transactional failures
    "deducted", "deduction", "undeducted", "overcharged", "double charged",
    "double deducted", "refund not received", "money lost", "money deducted",
    "amount deducted", "wrongly charged", "unauthorized charge",
    "unauthorized deduction", "fraudulent", "fraud", "scam",
    # Operational failures
    "failed", "failure", "not working", "completely broken",
    "undelivered", "not delivered", "lost", "missing",
    "stuck", "cannot access", "locked out", "account blocked",
    "account suspended", "account hacked", "data breach",
    "urgent", "emergency", "critical", "immediately", "asap",
    "escalate", "legal action", "consumer forum", "police complaint",
}

MEDIUM_KEYWORDS: set[str] = {
    "delayed", "delay", "late", "slow", "pending",
    "not received", "not working", "issue", "problem", "error",
    "complaint", "wrong", "incorrect", "broken", "damaged",
    "waiting", "no response", "ignored", "unsatisfied", "unhappy",
    "disappointed", "not resolved", "unresolved", "overdue",
    "glitch", "bug", "defective", "refund", "cancel", "cancelled",
}


def _keyword_urgency(text_lower: str) -> str:
    """Return urgency based on keyword matches."""
    for kw in HIGH_KEYWORDS:
        # Use word-boundary match; handle multi-word phrases too
        pattern = r'\b' + re.escape(kw) + r'\b'
        if re.search(pattern, text_lower):
            return "High"
    for kw in MEDIUM_KEYWORDS:
        pattern = r'\b' + re.escape(kw) + r'\b'
        if re.search(pattern, text_lower):
            return "Medium"
    return "Low"


# ── Layer 3: Emoji signals ─────────────────────────────────────────────────────
# Emojis commonly used by frustrated/angry users in complaint texts.

HIGH_EMOJIS: set[str] = {
    "😡", "🤬", "😠", "💢", "🔥", "⚠️", "🆘", "🚨", "❌", "🛑",
    "😤", "😱", "😰", "😨", "🤯", "💔", "🙅", "🙅‍♂️", "🙅‍♀️",
    "👎", "👎🏽", "👎🏾", "😒", "🤦", "🤦‍♂️", "🤦‍♀️", "😞", "😣",
    "😖", "😩", "😫", "🥵", "💸", "🤑",
}

MEDIUM_EMOJIS: set[str] = {
    "😕", "🙁", "☹️", "😟", "😔", "😐", "🤔", "😬", "😑",
    "⏳", "⌛", "🕐", "📢", "📣", "🔔", "❓", "❗", "⁉️",
    "😶", "🫤", "😮", "😯", "🤨",
}


def _emoji_urgency(text: str) -> str:
    """Return urgency based on emojis found in text."""
    chars = set(text)  # fast O(1) lookup per emoji
    # Also handle multi-char emoji sequences by scanning substrings
    for em in HIGH_EMOJIS:
        if em in text:
            return "High"
    for em in MEDIUM_EMOJIS:
        if em in text:
            return "Medium"
    return "Low"


def _merge(*urgencies: str) -> str:
    """Return the highest urgency from multiple signals."""
    return _RANK_REV[max(_RANK.get(u, 0) for u in urgencies)]


# ── Public API ────────────────────────────────────────────────────────────────

def analyse(text: str) -> dict:
    """
    Analyse complaint text and return an urgency hint.

    Combines:
      - VADER compound sentiment score
      - Domain-specific priority keywords
      - Emoji signals from the user's text

    Returns:
        {
            "compound":        float,   # VADER compound score (-1.0 to +1.0)
            "urgency_hint":    str,     # "Low" | "Medium" | "High"
            "urgency_sources": list,    # which signals triggered the final urgency
            "available":       bool,
        }
    """
    text_lower = text.lower()

    # Layer 1 — VADER
    if VADER_AVAILABLE and _analyzer is not None:
        scores   = _analyzer.polarity_scores(text)
        compound = scores["compound"]
        if compound <= -0.5:
            vader_urgency = "High"
        elif compound <= -0.1:
            vader_urgency = "Medium"
        else:
            vader_urgency = "Low"
    else:
        compound      = 0.0
        vader_urgency = "Unknown"

    # Layer 2 — Keywords
    kw_urgency = _keyword_urgency(text_lower)

    # Layer 3 — Emojis
    em_urgency = _emoji_urgency(text)

    # Merge: highest signal wins
    final = _merge(vader_urgency, kw_urgency, em_urgency)

    # Build source list for transparency
    sources = []
    if _RANK.get(vader_urgency, 0) == _RANK.get(final, 0):
        sources.append("sentiment")
    if _RANK.get(kw_urgency, 0) == _RANK.get(final, 0):
        sources.append("keywords")
    if _RANK.get(em_urgency, 0) == _RANK.get(final, 0):
        sources.append("emojis")

    return {
        "compound":        round(compound, 4),
        "urgency_hint":    final,
        "urgency_sources": sources,
        "available":       VADER_AVAILABLE,
    }


# ── Display helpers ───────────────────────────────────────────────────────────

URGENCY_EMOJI = {
    "High":    "🔴",
    "Medium":  "🟡",
    "Low":     "🟢",
    "Unknown": "⚪",
}

URGENCY_SOURCE_LABEL = {
    "sentiment": "VADER",
    "keywords":  "Keywords",
    "emojis":    "Emojis",
}
