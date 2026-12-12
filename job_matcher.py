"""Job description matching using TF-IDF cosine similarity and skill comparison."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from analyzer import SKILLS_DB, extract_skills


def _compute_tfidf_similarity(resume_text, jd_text):
    """Compute TF-IDF cosine similarity percentage between resume and job description."""
    if not resume_text.strip() or not jd_text.strip():
        return 0.0
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    try:
        tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
        sim = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])
        return round(max(0.0, min(1.0, sim)) * 100.0, 1)
    except ValueError:
        return 0.0


def match_job_description(resume_text, resume_skills, jd_text):
    """Compare resume against a job description and return match metrics."""
    jd_skills_info = extract_skills(jd_text)
    jd_skills = jd_skills_info["technical_skills"]

    resume_skill_set = set(resume_skills)
    jd_skill_set = set(jd_skills)

    matched_skills = sorted(resume_skill_set & jd_skill_set)
    missing_skills = sorted(jd_skill_set - resume_skill_set)

    tfidf_similarity = _compute_tfidf_similarity(resume_text, jd_text)

    if jd_skill_set:
        skill_match_score = round((len(matched_skills) / len(jd_skill_set)) * 100.0, 1)
        compatibility_score = round((0.65 * skill_match_score) + (0.35 * tfidf_similarity), 1)
    else:
        skill_match_score = tfidf_similarity
        compatibility_score = tfidf_similarity

    compatibility_score = min(100.0, max(0.0, compatibility_score))

    # Build prioritized learning recommendations: missing skills first, then adjacent category skills
    recommended_skills = list(missing_skills)
    if len(recommended_skills) < 6:
        jd_categories = jd_skills_info.get("skills_by_category", {}).keys()
        for cat in jd_categories:
            for candidate_skill in SKILLS_DB.get(cat, []):
                if candidate_skill not in resume_skill_set and candidate_skill not in recommended_skills:
                    recommended_skills.append(candidate_skill)
                if len(recommended_skills) >= 6:
                    break
            if len(recommended_skills) >= 6:
                break

    return {
        "compatibility_score": compatibility_score,
        "tfidf_similarity": tfidf_similarity,
        "skill_match_score": skill_match_score,
        "jd_skills": jd_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "recommended_skills": recommended_skills[:8],
    }
