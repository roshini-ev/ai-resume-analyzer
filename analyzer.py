"""NLP and rule-based resume information extraction module."""

import re

# Configurable technical skills dictionary grouped by domain
SKILLS_DB = {
    "Programming Languages": [
        "Python", "Java", "C", "C++", "C#", "JavaScript", "TypeScript",
        "Go", "Rust", "Ruby", "PHP", "Swift", "Kotlin", "R", "Scala",
        "Dart", "SQL", "Bash", "PowerShell", "MATLAB",
    ],
    "Web & Frameworks": [
        "HTML5", "CSS3", "React", "Angular", "Vue.js", "Next.js",
        "Node.js", "Express.js", "Flask", "Django", "FastAPI",
        "Spring Boot", "ASP.NET", "Tailwind CSS", "Bootstrap",
        "jQuery", "GraphQL", "REST API",
    ],
    "Data Science & AI/ML": [
        "Machine Learning", "Deep Learning", "NLP", "Computer Vision",
        "Scikit-learn", "TensorFlow", "PyTorch", "Keras", "Pandas",
        "NumPy", "SciPy", "Matplotlib", "Seaborn", "OpenCV",
        "Hugging Face", "LangChain", "NLTK", "spaCy", "Data Analysis",
        "Statistics", "XGBoost", "LightGBM",
    ],
    "Databases": [
        "MySQL", "PostgreSQL", "SQLite", "MongoDB", "Redis",
        "Firebase", "Oracle", "Cassandra", "DynamoDB", "Elasticsearch",
        "BigQuery",
    ],
    "Cloud & DevOps": [
        "AWS", "Azure", "Google Cloud", "Docker", "Kubernetes", "Git",
        "GitHub", "GitLab", "CI/CD", "Jenkins", "Linux", "Terraform",
        "Ansible", "Render", "Heroku", "Vercel", "Nginx",
    ],
    "Tools & Core CS": [
        "Data Structures", "Algorithms", "OOP", "DBMS",
        "Operating Systems", "Computer Networks", "System Design",
        "Agile", "Scrum", "Jira", "Postman", "VS Code", "Jupyter",
        "Power BI", "Tableau", "Excel", "Figma",
    ],
}

# Common aliases/variants mapped to canonical skill names
SKILL_ALIASES = {
    "html": "HTML5",
    "css": "CSS3",
    "js": "JavaScript",
    "ts": "TypeScript",
    "cpp": "C++",
    "csharp": "C#",
    "reactjs": "React",
    "react.js": "React",
    "vuejs": "Vue.js",
    "nextjs": "Next.js",
    "nodejs": "Node.js",
    "node": "Node.js",
    "expressjs": "Express.js",
    "sklearn": "Scikit-learn",
    "scikit learn": "Scikit-learn",
    "tf": "TensorFlow",
    "ml": "Machine Learning",
    "dl": "Deep Learning",
    "natural language processing": "NLP",
    "postgres": "PostgreSQL",
    "mongo": "MongoDB",
    "gcp": "Google Cloud",
    "google cloud platform": "Google Cloud",
    "k8s": "Kubernetes",
    "rest": "REST API",
    "restful api": "REST API",
    "restful apis": "REST API",
    "rest apis": "REST API",
    "dsa": "Data Structures",
    "object oriented programming": "OOP",
    "object-oriented programming": "OOP",
    "tailwind": "Tailwind CSS",
    "pymupdf": "Python",
    "chart.js": "JavaScript",
}

SECTION_HEADERS = {
    "summary": [
        "summary", "professional summary", "career objective", "objective",
        "profile", "about me", "career summary",
    ],
    "education": [
        "education", "academic background", "academic qualifications",
        "educational qualifications", "qualifications",
    ],
    "skills": [
        "skills", "technical skills", "core competencies", "technologies",
        "tech stack", "tools and technologies", "programming languages",
    ],
    "projects": [
        "projects", "academic projects", "personal projects", "key projects",
        "selected projects", "project experience",
    ],
    "experience": [
        "experience", "work experience", "internships", "internship",
        "professional experience", "employment history", "work history",
    ],
    "certifications": [
        "certifications", "certificates", "licenses & certifications",
        "courses & certifications", "training & certifications",
    ],
    "achievements": [
        "achievements", "honors", "awards", "accomplishments",
        "honors & awards", "extracurricular", "extracurricular activities",
        "activities",
    ],
}

ACTION_VERBS = {
    "built", "developed", "designed", "implemented", "created", "engineered",
    "architected", "optimized", "improved", "reduced", "increased", "automated",
    "deployed", "led", "managed", "collaborated", "researched", "analyzed",
    "trained", "evaluated", "integrated", "launched", "delivered", "migrated",
}


def _compile_term_pattern(term):
    """Build a regex pattern that safely matches tech terms like C++, C#, Node.js."""
    escaped = re.escape(term.lower())
    return re.compile(rf"(?<![a-z0-9_+#.]){escaped}(?![a-z0-9_+#])", re.IGNORECASE)


# Precompile skill patterns for fast matching
_SKILL_PATTERNS = []
for category, skills in SKILLS_DB.items():
    for skill in skills:
        _SKILL_PATTERNS.append((category, skill, _compile_term_pattern(skill)))

_ALIAS_PATTERNS = []
_CANONICAL_TO_CATEGORY = {
    skill: cat for cat, skills in SKILLS_DB.items() for skill in skills
}
for alias, canonical in SKILL_ALIASES.items():
    cat = _CANONICAL_TO_CATEGORY.get(canonical, "Tools & Core CS")
    _ALIAS_PATTERNS.append((cat, canonical, _compile_term_pattern(alias)))


def extract_skills(text):
    """Identify technical skills by category and extract programming languages."""
    categorized = {cat: [] for cat in SKILLS_DB}
    seen = set()

    for cat, skill, pattern in _SKILL_PATTERNS:
        if pattern.search(text) and skill not in seen:
            categorized[cat].append(skill)
            seen.add(skill)

    for cat, canonical, pattern in _ALIAS_PATTERNS:
        if pattern.search(text) and canonical not in seen:
            categorized[cat].append(canonical)
            seen.add(canonical)

    # Remove empty categories for clean display while keeping order
    non_empty_categories = {k: sorted(v) for k, v in categorized.items() if v}
    all_skills = sorted(seen)
    programming_languages = sorted(categorized.get("Programming Languages", []))

    return {
        "technical_skills": all_skills,
        "programming_languages": programming_languages,
        "skills_by_category": non_empty_categories,
    }


def extract_personal_info(text):
    """Extract candidate name, email, phone, LinkedIn, GitHub, and location."""
    email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    phone_match = re.search(
        r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3,5}\)?[\s.-]?)?\d{3,5}[\s.-]?\d{4,5}",
        text,
    )
    linkedin_match = re.search(
        r"(?:https?://)?(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+/?",
        text,
        re.IGNORECASE,
    )
    github_match = re.search(
        r"(?:https?://)?(?:www\.)?github\.com/[a-zA-Z0-9_-]+/?",
        text,
        re.IGNORECASE,
    )

    # Heuristic for candidate name: first clean line near top without contact/header tokens
    all_header_words = {h for headers in SECTION_HEADERS.values() for h in headers}
    name = "Candidate"
    for line in text.split("\n")[:8]:
        stripped = line.strip()
        if not stripped:
            continue
        lower = stripped.lower()
        if "@" in stripped or "http" in lower or "linkedin" in lower or "github" in lower:
            continue
        if re.search(r"\d{4,}", stripped):
            continue
        if lower.rstrip(":") in all_header_words:
            continue
        words = stripped.split()
        if 1 <= len(words) <= 4 and all(re.match(r"^[A-Za-z.\-']+$", w) for w in words):
            name = stripped.title() if stripped.isupper() else stripped
            break

    return {
        "name": name,
        "email": email_match.group(0) if email_match else "",
        "phone": phone_match.group(0).strip() if phone_match else "",
        "linkedin": linkedin_match.group(0) if linkedin_match else "",
        "github": github_match.group(0) if github_match else "",
    }


def detect_sections(text):
    """Split resume text into recognized sections using heading heuristics."""
    sections = {}
    current_section = "header"
    sections[current_section] = []

    header_lookup = {}
    for canonical, aliases in SECTION_HEADERS.items():
        for alias in aliases:
            header_lookup[alias] = canonical

    for raw_line in text.split("\n"):
        line = raw_line.strip()
        if not line:
            continue
        # Clean punctuation/decorations to check if line is a section heading
        normalized = re.sub(r"[:\-–—|_•*]+$", "", line).strip().lower()
        normalized = re.sub(r"^[:\-–—|_•*]+", "", normalized).strip()

        if len(normalized.split()) <= 5 and normalized in header_lookup:
            current_section = header_lookup[normalized]
            sections.setdefault(current_section, [])
        else:
            sections.setdefault(current_section, []).append(line)

    return sections


def _group_entries(lines):
    """Group bullet/paragraph lines into readable items."""
    if not lines:
        return []
    entries = []
    for line in lines:
        clean = re.sub(r"^[•●▪▫\-–*]+\s*", "", line).strip()
        if clean:
            entries.append(clean)
    return entries


def extract_education(text, sections):
    """Extract education entries and degree/GPA indicators."""
    edu_lines = sections.get("education", [])
    degree_pattern = re.compile(
        r"\b(B\.?Tech|B\.?E\.?|B\.?Sc|B\.?C\.?A|M\.?Tech|M\.?E\.?|M\.?Sc|M\.?C\.?A|MBA|Ph\.?D|Bachelor|Master|Diploma|12th|10th|High School|Intermediate)\b",
        re.IGNORECASE,
    )
    gpa_pattern = re.compile(r"\b(CGPA|GPA|Percentage|Grade)\s*[:\-]?\s*\d+(?:\.\d+)?", re.IGNORECASE)

    items = _group_entries(edu_lines)
    degrees_found = sorted(set(m.group(0) for m in degree_pattern.finditer(text)))
    gpa_found = [m.group(0) for m in gpa_pattern.finditer(text)]

    # Fallback if education heading wasn't matched but degrees appear
    if not items and degrees_found:
        for line in text.split("\n"):
            if degree_pattern.search(line):
                items.append(line.strip())

    return {
        "items": items[:10],
        "degrees": degrees_found,
        "gpa_mentions": gpa_found,
    }


def extract_projects(sections):
    """Extract project lines and estimate distinct project count."""
    proj_lines = sections.get("projects", [])
    items = _group_entries(proj_lines)
    # Count likely project headers (lines with |, –, :, or title-like short lines)
    project_titles = [
        line for line in proj_lines
        if not line.startswith(("•", "-", "*")) and len(line.split()) <= 14
    ]
    estimated_count = max(len(project_titles), min(len(items), 1 if items else 0))
    return {
        "items": items[:15],
        "estimated_count": estimated_count,
    }


def extract_experience(sections):
    """Extract internship and work experience entries."""
    exp_lines = sections.get("experience", [])
    items = _group_entries(exp_lines)
    role_lines = [
        line for line in exp_lines
        if not line.startswith(("•", "-", "*")) and len(line.split()) <= 14
    ]
    estimated_count = max(len(role_lines), 1 if items else 0)
    return {
        "items": items[:15],
        "estimated_count": estimated_count,
    }


def extract_certifications(text, sections):
    """Extract certifications from section or certificate keywords."""
    cert_lines = sections.get("certifications", [])
    items = _group_entries(cert_lines)

    if not items:
        cert_kw = re.compile(
            r"\b(certified|certification|certificate|coursera|udemy|nptel|aws certified|google cloud|microsoft certified)\b",
            re.IGNORECASE,
        )
        for line in text.split("\n"):
            if cert_kw.search(line):
                items.append(line.strip())

    return items[:10]


def extract_achievements(text, sections):
    """Extract achievements, awards, and hackathon/competition highlights."""
    ach_lines = sections.get("achievements", [])
    items = _group_entries(ach_lines)

    if not items:
        ach_kw = re.compile(
            r"\b(winner|finalist|hackathon|1st place|2nd place|3rd place|rank|award|scholarship|dean's list|leetcode|codechef|codeforces)\b",
            re.IGNORECASE,
        )
        for line in text.split("\n"):
            if ach_kw.search(line):
                items.append(line.strip())

    return items[:10]


def analyze_resume_text(text):
    """Run full NLP and rule-based extraction on resume text."""
    personal_info = extract_personal_info(text)
    sections = detect_sections(text)
    skills_info = extract_skills(text)
    education = extract_education(text, sections)
    projects = extract_projects(sections)
    experience = extract_experience(sections)
    certifications = extract_certifications(text, sections)
    achievements = extract_achievements(text, sections)

    words = text.split()
    metrics_matches = re.findall(
        r"\b\d+(?:\.\d+)?%|\$\d+|\b\d+\+\s*(?:users|clients|projects|students|requests|datasets)|\b\d+x\b",
        text,
        re.IGNORECASE,
    )
    action_verb_hits = sorted(
        {w.lower().strip(".,;:") for w in words if w.lower().strip(".,;:") in ACTION_VERBS}
    )
    bullet_count = sum(
        1 for line in text.split("\n") if line.strip().startswith(("•", "-", "*", "●", "▪"))
    )

    detected_sections = [k for k, v in sections.items() if k != "header" and v]

    return {
        "personal_info": personal_info,
        "education": education,
        "technical_skills": skills_info["technical_skills"],
        "programming_languages": skills_info["programming_languages"],
        "skills_by_category": skills_info["skills_by_category"],
        "projects": projects,
        "experience": experience,
        "certifications": certifications,
        "achievements": achievements,
        "summary_present": "summary" in detected_sections,
        "detected_sections": detected_sections,
        "quality_signals": {
            "word_count": len(words),
            "bullet_count": bullet_count,
            "metrics_count": len(metrics_matches),
            "action_verbs_used": action_verb_hits,
            "has_summary": "summary" in detected_sections,
        },
    }
