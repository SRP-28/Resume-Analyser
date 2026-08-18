"""
feedback.py — Smart suggestion engine based on resume score and ATS analysis.
"""


def generate_feedback(sections_found: dict, score_result: dict, ats_result: dict, job_role: str) -> list:
    """
    Generate a prioritized list of improvement suggestions.
    Each suggestion is a dict: {priority, category, icon, title, description}
    """
    suggestions = []

    total_score = score_result.get("total_score", 0)
    ats_score = ats_result.get("ats_score", 0)
    missing_keywords = ats_result.get("missing_keywords", [])
    breakdown = score_result.get("breakdown", {})

    # ── Section-based feedback ──────────────────────────────────────────────

    if not sections_found.get("contact"):
        suggestions.append({
            "priority": 1,
            "category": "Structure",
            "icon": "📞",
            "title": "Add Contact Information",
            "description": "Your resume is missing contact details. Add your email, phone number, and LinkedIn profile URL at the top."
        })

    if not sections_found.get("summary"):
        suggestions.append({
            "priority": 2,
            "category": "Structure",
            "icon": "📝",
            "title": "Add a Professional Summary",
            "description": "A 2-3 sentence professional summary at the top helps recruiters quickly understand your profile."
        })

    if not sections_found.get("skills"):
        suggestions.append({
            "priority": 1,
            "category": "Content",
            "icon": "🛠️",
            "title": "Add a Skills Section",
            "description": "A dedicated Skills section is critical for ATS screening. List your technical and soft skills clearly."
        })

    if not sections_found.get("education"):
        suggestions.append({
            "priority": 2,
            "category": "Content",
            "icon": "🎓",
            "title": "Add Education Details",
            "description": "Include your degree, institution name, graduation year, and CGPA/percentage."
        })

    if not sections_found.get("experience"):
        suggestions.append({
            "priority": 2,
            "category": "Content",
            "icon": "💼",
            "title": "Add Work / Internship Experience",
            "description": "Even if you lack full-time work experience, include internships, freelance work, or part-time roles."
        })

    if not sections_found.get("projects"):
        suggestions.append({
            "priority": 1,
            "category": "Content",
            "icon": "🚀",
            "title": "Add a Projects Section",
            "description": "Showcase at least 2-3 projects with technologies used and outcomes. This is highly valued for fresher profiles."
        })

    if not sections_found.get("certifications"):
        suggestions.append({
            "priority": 3,
            "category": "Enhancement",
            "icon": "🏅",
            "title": "Add Certifications",
            "description": "Add certifications from Coursera, NPTEL, Udemy, or Google to strengthen your profile."
        })

    # ── ATS-based feedback ──────────────────────────────────────────────────

    if ats_score < 40:
        suggestions.append({
            "priority": 1,
            "category": "ATS",
            "icon": "🔍",
            "title": f"Low ATS Match for {job_role} ({ats_score}%)",
            "description": f"Your resume matches only {ats_score}% of expected keywords for {job_role}. Add more role-specific skills and technologies."
        })
    elif ats_score < 65:
        suggestions.append({
            "priority": 2,
            "category": "ATS",
            "icon": "⚡",
            "title": f"Improve ATS Score for {job_role}",
            "description": f"Your ATS match is {ats_score}%. Add missing keywords naturally within your skills and experience sections."
        })

    if missing_keywords:
        top_missing = missing_keywords[:8]
        suggestions.append({
            "priority": 2,
            "category": "Keywords",
            "icon": "🔑",
            "title": "Add Missing Role Keywords",
            "description": f"Consider adding these keywords to your resume: {', '.join(top_missing)}."
        })

    # ── Score-based feedback ────────────────────────────────────────────────

    if total_score < 50:
        suggestions.append({
            "priority": 1,
            "category": "Overall",
            "icon": "⚠️",
            "title": "Resume Needs Significant Improvement",
            "description": "Your resume score is below 50. Focus on adding missing sections and ensuring all key information is present."
        })

    # ── General best-practice tips ──────────────────────────────────────────

    suggestions.append({
        "priority": 3,
        "category": "Formatting",
        "icon": "📐",
        "title": "Use a Clean, ATS-Friendly Format",
        "description": "Avoid tables, graphics, and headers/footers. Use standard fonts (Arial, Calibri) and keep margins consistent."
    })

    suggestions.append({
        "priority": 3,
        "category": "Formatting",
        "icon": "📊",
        "title": "Quantify Your Achievements",
        "description": "Use numbers where possible, e.g., 'Improved performance by 30%' or 'Completed 5 client projects'. This makes your resume stand out."
    })

    suggestions.append({
        "priority": 3,
        "category": "Enhancement",
        "icon": "🔗",
        "title": "Add GitHub / Portfolio Link",
        "description": "A GitHub profile or portfolio link significantly boosts your credibility, especially for technical roles."
    })

    # Sort by priority (1 = highest)
    suggestions.sort(key=lambda x: x["priority"])

    return suggestions
