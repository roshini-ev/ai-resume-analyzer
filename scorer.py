"""Rule-based resume scoring engine (100-point rubric)."""

DISCLAIMER = (
    "Note: This score is an indicative assessment generated from automated resume "
    "structure, section completeness, and skill detection. It is not a guaranteed "
    "hiring prediction."
)


def score_resume(extracted_data):
    """Calculate a transparent 100-point score across 6 rubric categories."""
    skills = extracted_data.get("technical_skills", [])
    prog_langs = extracted_data.get("programming_languages", [])
    skills_by_cat = extracted_data.get("skills_by_category", {})
    education = extracted_data.get("education", {})
    projects = extracted_data.get("projects", {})
    experience = extracted_data.get("experience", {})
    certifications = extracted_data.get("certifications", [])
    achievements = extracted_data.get("achievements", [])
    personal = extracted_data.get("personal_info", {})
    signals = extracted_data.get("quality_signals", {})
    detected_sections = extracted_data.get("detected_sections", [])

    # 1. Skills (25 points)
    # Up to 15 pts for breadth (15+ skills = full 15), 6 pts for category diversity, 4 pts for programming languages
    skill_count_pts = min(len(skills), 15) * 1.0
    category_pts = min(len(skills_by_cat), 4) * 1.5
    lang_pts = min(len(prog_langs), 2) * 2.0
    skills_score = round(min(25.0, skill_count_pts + category_pts + lang_pts), 1)

    # 2. Education (15 points)
    edu_score = 0.0
    if "education" in detected_sections or education.get("items"):
        edu_score += 6.0
    if education.get("degrees"):
        edu_score += 5.0
    if education.get("gpa_mentions") or len(education.get("items", [])) >= 2:
        edu_score += 4.0
    edu_score = round(min(15.0, edu_score), 1)

    # 3. Projects (20 points)
    proj_items = projects.get("items", [])
    proj_count = projects.get("estimated_count", 0)
    proj_score = 0.0
    if proj_items:
        proj_score += 6.0  # Section present with content
        proj_score += min(proj_count, 3) * 3.0  # Up to 9 pts for 3 projects
        if len(signals.get("action_verbs_used", [])) >= 3:
            proj_score += 3.0
        if signals.get("metrics_count", 0) >= 1:
            proj_score += 2.0
    proj_score = round(min(20.0, proj_score), 1)

    # 4. Experience / Internships (20 points)
    exp_items = experience.get("items", [])
    exp_count = experience.get("estimated_count", 0)
    exp_score = 0.0
    if exp_items:
        exp_score += 8.0
        exp_score += min(exp_count, 2) * 4.0
        if len(signals.get("action_verbs_used", [])) >= 4:
            exp_score += 2.0
        if signals.get("metrics_count", 0) >= 2:
            exp_score += 2.0
    exp_score = round(min(20.0, exp_score), 1)

    # 5. Certifications & Achievements (10 points)
    cert_score = 0.0
    if certifications:
        cert_score += min(len(certifications), 3) * 2.5
    if achievements:
        cert_score += min(len(achievements), 2) * 1.5
    cert_score = round(min(10.0, cert_score), 1)

    # 6. Formatting & Completeness (10 points)
    fmt_score = 0.0
    word_count = signals.get("word_count", 0)
    if 200 <= word_count <= 1000:
        fmt_score += 3.0
    elif 120 <= word_count < 200 or 1000 < word_count <= 1400:
        fmt_score += 1.5

    if personal.get("email") and personal.get("phone"):
        fmt_score += 2.0
    elif personal.get("email") or personal.get("phone"):
        fmt_score += 1.0

    if personal.get("linkedin") or personal.get("github"):
        fmt_score += 1.5

    if len(detected_sections) >= 4:
        fmt_score += 2.0
    elif len(detected_sections) >= 2:
        fmt_score += 1.0

    if signals.get("bullet_count", 0) >= 4:
        fmt_score += 1.5

    fmt_score = round(min(10.0, fmt_score), 1)

    overall = round(
        skills_score + edu_score + proj_score + exp_score + cert_score + fmt_score,
        1,
    )

    if overall >= 85:
        rating = "Excellent"
    elif overall >= 70:
        rating = "Strong"
    elif overall >= 50:
        rating = "Fair"
    else:
        rating = "Needs Improvement"

    return {
        "overall_score": overall,
        "rating": rating,
        "disclaimer": DISCLAIMER,
        "breakdown": {
            "skills": {"label": "Technical Skills", "score": skills_score, "max": 25},
            "education": {"label": "Education", "score": edu_score, "max": 15},
            "projects": {"label": "Projects", "score": proj_score, "max": 20},
            "experience": {"label": "Experience & Internships", "score": exp_score, "max": 20},
            "certifications": {"label": "Certifications & Awards", "score": cert_score, "max": 10},
            "formatting": {"label": "Formatting & Completeness", "score": fmt_score, "max": 10},
        },
    }
