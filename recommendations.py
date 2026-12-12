"""Actionable resume improvement recommendation generator."""


def generate_recommendations(extracted_data, scores):
    """Generate categorized, actionable suggestions based on resume analysis."""
    recommendations = []
    skills = extracted_data.get("technical_skills", [])
    skills_by_cat = extracted_data.get("skills_by_category", {})
    personal = extracted_data.get("personal_info", {})
    projects = extracted_data.get("projects", {})
    experience = extracted_data.get("experience", {})
    certifications = extracted_data.get("certifications", [])
    achievements = extracted_data.get("achievements", [])
    signals = extracted_data.get("quality_signals", {})
    detected_sections = set(extracted_data.get("detected_sections", []))

    # 1. Missing or thin technical skills
    if len(skills) < 6:
        recommendations.append(
            {
                "category": "Technical Skills",
                "priority": "High",
                "title": "Expand Your Technical Skills Section",
                "detail": (
                    f"Only {len(skills)} technical skill(s) were detected. Add relevant languages, "
                    "frameworks, databases, and tools (e.g., Git, SQL, Docker, REST APIs) that match your target role."
                ),
            }
        )
    elif len(skills_by_cat) < 3:
        recommendations.append(
            {
                "category": "Technical Skills",
                "priority": "Medium",
                "title": "Show Broader Stack Coverage",
                "detail": (
                    "Group your skills across categories such as Languages, Frameworks, Databases, "
                    "and Cloud/DevOps tools so recruiters can quickly assess full-stack readiness."
                ),
            }
        )

    # 2. Missing resume sections
    expected_sections = {
        "education": "Education",
        "skills": "Technical Skills",
        "projects": "Projects",
        "experience": "Experience / Internships",
    }
    missing_core = [label for key, label in expected_sections.items() if key not in detected_sections]
    if missing_core:
        recommendations.append(
            {
                "category": "Resume Structure",
                "priority": "High",
                "title": "Add Missing Core Resume Sections",
                "detail": (
                    f"Clear headings were not detected for: {', '.join(missing_core)}. "
                    "Use standard section titles so both ATS parsers and recruiters can scan your resume easily."
                ),
            }
        )

    # 3. Professional Summary
    if not signals.get("has_summary"):
        recommendations.append(
            {
                "category": "Professional Summary",
                "priority": "Medium",
                "title": "Add a Concise Professional Summary",
                "detail": (
                    "Include a 2-3 line Career Objective or Professional Summary at the top highlighting "
                    "your degree, primary tech stack, and target software/AI engineering role."
                ),
            }
        )

    # 4. Weak or few project descriptions
    proj_items = projects.get("items", [])
    if not proj_items:
        recommendations.append(
            {
                "category": "Projects",
                "priority": "High",
                "title": "Include Technical Projects with Tech Stack",
                "detail": (
                    "Add 2-3 academic or personal projects detailing the problem solved, "
                    "technologies used, and your specific implementation."
                ),
            }
        )
    elif projects.get("estimated_count", 0) < 2 or len(signals.get("action_verbs_used", [])) < 3:
        recommendations.append(
            {
                "category": "Projects",
                "priority": "Medium",
                "title": "Strengthen Project Descriptions with Action Verbs",
                "detail": (
                    "Start project bullets with strong action verbs (e.g., Built, Engineered, Optimized, "
                    "Deployed) and explicitly list the frameworks and libraries used."
                ),
            }
        )

    # 5. Missing measurable achievements
    if signals.get("metrics_count", 0) < 2:
        recommendations.append(
            {
                "category": "Measurable Impact",
                "priority": "High",
                "title": "Quantify Your Achievements with Metrics",
                "detail": (
                    "Very few numerical metrics were found. Add measurable outcomes such as "
                    "'improved accuracy to 92%', 'reduced API latency by 35%', or 'processed 10,000+ records'."
                ),
            }
        )

    # 6. Experience / Internships
    if not experience.get("items"):
        recommendations.append(
            {
                "category": "Experience",
                "priority": "Medium",
                "title": "Highlight Internships, Freelance, or Lab Experience",
                "detail": (
                    "No internship or work experience section was detected. If you are a student, "
                    "include summer internships, open-source contributions, or teaching assistantships."
                ),
            }
        )

    # 7. Certifications & Achievements
    if not certifications and not achievements:
        recommendations.append(
            {
                "category": "Certifications & Awards",
                "priority": "Low",
                "title": "Add Relevant Certifications or Hackathon Achievements",
                "detail": (
                    "Listing verified certifications (e.g., AWS, Coursera, NPTEL) or coding/hackathon "
                    "achievements strengthens credibility for entry-level technical roles."
                ),
            }
        )

    # 8. Formatting & Contact completeness
    word_count = signals.get("word_count", 0)
    if word_count < 200:
        recommendations.append(
            {
                "category": "Formatting",
                "priority": "High",
                "title": "Resume Content Is Too Brief",
                "detail": (
                    f"Your resume has {word_count} words. Aim for 350-650 words on a single page "
                    "with detailed bullet points for projects and coursework."
                ),
            }
        )
    elif word_count > 1000:
        recommendations.append(
            {
                "category": "Formatting",
                "priority": "Medium",
                "title": "Condense Resume Length for Better Readability",
                "detail": (
                    f"Your resume has {word_count} words. For students and early-career engineers, "
                    "trim older or repetitive details to keep the resume concise (1-2 pages)."
                ),
            }
        )

    if not personal.get("linkedin") or not personal.get("github"):
        missing_links = [
            name for name, val in [("LinkedIn", personal.get("linkedin")), ("GitHub", personal.get("github"))] if not val
        ]
        recommendations.append(
            {
                "category": "Formatting",
                "priority": "Medium",
                "title": f"Add Your {' and '.join(missing_links)} Profile Link(s)",
                "detail": (
                    "Include clickable GitHub and LinkedIn URLs in your contact header so reviewers "
                    "can inspect your code repositories and professional profile."
                ),
            }
        )

    if not recommendations:
        recommendations.append(
            {
                "category": "Overall",
                "priority": "Low",
                "title": "Strong Resume Foundation — Tailor for Each Role",
                "detail": (
                    "Your resume covers all core sections and strong technical signals. Use the Job "
                    "Description Matcher to tailor keywords for each specific job posting."
                ),
            }
        )

    return recommendations
