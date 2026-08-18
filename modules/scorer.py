"""
scorer.py — Resume scoring engine based on section presence and content quality.
"""

import re


# Scoring weights for each section
SECTION_WEIGHTS = {
    "contact":        10,
    "summary":        10,
    "skills":         20,
    "education":      15,
    "experience":     20,
    "projects":       15,
    "certifications":  5,
    "achievements":    5,
}


def score_resume(text: str, sections_found: dict) -> dict:
    """
    Score a resume out of 100 based on:
    - Section presence (weighted)
    - Content quality checks
    Returns a dict with total score and per-section breakdown.
    """
    breakdown = {}
    total = 0

    for section, weight in SECTION_WEIGHTS.items():
        if sections_found.get(section, False):
            earned = weight
        else:
            earned = 0
        breakdown[section] = {
            "present": sections_found.get(section, False),
            "weight": weight,
            "earned": earned
        }
        total += earned

    # Bonus checks on text quality
    bonus = _calculate_bonus(text)
    total = min(100, total + bonus["total_bonus"])

    return {
        "total_score": total,
        "breakdown": breakdown,
        "bonus": bonus
    }


def _calculate_bonus(text: str) -> dict:
    """Award small bonuses for quality signals in the resume text."""
    bonus_items = []
    total_bonus = 0
    text_lower = text.lower()

    # Word count check: resumes should be 300–800 words
    words = len(text.split())
    if 300 <= words <= 800:
        bonus_items.append({"label": "Good resume length", "points": 2})
        total_bonus += 2
    elif words > 800:
        bonus_items.append({"label": "Resume is too long (keep it concise)", "points": 0})

    # Has measurable achievements (numbers/percentages)
    if re.search(r'\d+\s*(%|percent|projects?|years?|months?|clients?)', text_lower):
        bonus_items.append({"label": "Includes quantifiable achievements", "points": 3})
        total_bonus += 3

    # Has GitHub / portfolio link
    if re.search(r'github\.com|portfolio|behance|dribbble', text_lower):
        bonus_items.append({"label": "Includes GitHub / portfolio link", "points": 3})
        total_bonus += 3

    # Has LinkedIn
    if "linkedin" in text_lower:
        bonus_items.append({"label": "LinkedIn profile included", "points": 2})
        total_bonus += 2

    return {"bonus_items": bonus_items, "total_bonus": total_bonus}


def get_score_label(score: int) -> dict:
    """Return a human-readable label and color for a score."""
    if score >= 85:
        return {"label": "Excellent", "color": "#00e676", "emoji": "🏆"}
    elif score >= 70:
        return {"label": "Good", "color": "#69f0ae", "emoji": "✅"}
    elif score >= 55:
        return {"label": "Average", "color": "#ffeb3b", "emoji": "⚠️"}
    elif score >= 40:
        return {"label": "Below Average", "color": "#ff9800", "emoji": "📉"}
    else:
        return {"label": "Needs Work", "color": "#f44336", "emoji": "❌"}
