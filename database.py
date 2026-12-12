"""SQLite database setup and CRUD helpers for AI Resume Analyzer."""

import json
import os
import sqlite3
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "ai_resume_analyzer.db"))


def get_connection():
    """Return a SQLite connection with row factory and foreign keys enabled."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    """Create database tables if they do not already exist."""
    conn = get_connection()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                file_type TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                raw_text TEXT NOT NULL,
                word_count INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resume_id INTEGER NOT NULL,
                candidate_name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                overall_score REAL NOT NULL,
                skills_score REAL NOT NULL,
                education_score REAL NOT NULL,
                projects_score REAL NOT NULL,
                experience_score REAL NOT NULL,
                certifications_score REAL NOT NULL,
                formatting_score REAL NOT NULL,
                extracted_data TEXT NOT NULL,
                recommendations TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (resume_id) REFERENCES resumes (id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS job_comparisons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_id INTEGER NOT NULL,
                job_title TEXT NOT NULL,
                job_description TEXT NOT NULL,
                compatibility_score REAL NOT NULL,
                tfidf_similarity REAL NOT NULL,
                skill_match_score REAL NOT NULL,
                matched_skills TEXT NOT NULL,
                missing_skills TEXT NOT NULL,
                recommended_skills TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (analysis_id) REFERENCES analyses (id) ON DELETE CASCADE
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def _utc_now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def save_resume_and_analysis(
    filename,
    file_type,
    file_size,
    raw_text,
    word_count,
    extracted_data,
    scores,
    recommendations,
):
    """Persist a parsed resume and its analysis results; return the new analysis ID."""
    conn = get_connection()
    now = _utc_now_iso()
    personal = extracted_data.get("personal_info", {})
    candidate_name = personal.get("name") or "Candidate"
    email = personal.get("email") or ""
    phone = personal.get("phone") or ""
    breakdown = scores.get("breakdown", {})

    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO resumes (filename, file_type, file_size, raw_text, word_count, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (filename, file_type, file_size, raw_text, word_count, now),
        )
        resume_id = cur.lastrowid

        cur.execute(
            """
            INSERT INTO analyses (
                resume_id, candidate_name, email, phone,
                overall_score, skills_score, education_score,
                projects_score, experience_score, certifications_score,
                formatting_score, extracted_data, recommendations, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                resume_id,
                candidate_name,
                email,
                phone,
                scores.get("overall_score", 0),
                breakdown.get("skills", {}).get("score", 0),
                breakdown.get("education", {}).get("score", 0),
                breakdown.get("projects", {}).get("score", 0),
                breakdown.get("experience", {}).get("score", 0),
                breakdown.get("certifications", {}).get("score", 0),
                breakdown.get("formatting", {}).get("score", 0),
                json.dumps(extracted_data),
                json.dumps(recommendations),
                now,
            ),
        )
        analysis_id = cur.lastrowid
        conn.commit()
        return analysis_id
    finally:
        conn.close()


def save_job_comparison(analysis_id, job_title, job_description, match_result):
    """Save a job description comparison linked to an analysis."""
    conn = get_connection()
    now = _utc_now_iso()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO job_comparisons (
                analysis_id, job_title, job_description,
                compatibility_score, tfidf_similarity, skill_match_score,
                matched_skills, missing_skills, recommended_skills, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                analysis_id,
                job_title or "Target Role",
                job_description,
                match_result.get("compatibility_score", 0),
                match_result.get("tfidf_similarity", 0),
                match_result.get("skill_match_score", 0),
                json.dumps(match_result.get("matched_skills", [])),
                json.dumps(match_result.get("missing_skills", [])),
                json.dumps(match_result.get("recommended_skills", [])),
                now,
            ),
        )
        comparison_id = cur.lastrowid
        conn.commit()
        return comparison_id
    finally:
        conn.close()


def get_analysis_by_id(analysis_id):
    """Fetch full analysis record joined with resume metadata."""
    conn = get_connection()
    try:
        row = conn.execute(
            """
            SELECT a.*, r.filename, r.file_type, r.file_size, r.raw_text, r.word_count
            FROM analyses a
            JOIN resumes r ON a.resume_id = r.id
            WHERE a.id = ?
            """,
            (analysis_id,),
        ).fetchone()
        if not row:
            return None
        record = dict(row)
        record["extracted_data"] = json.loads(record["extracted_data"])
        record["recommendations"] = json.loads(record["recommendations"])
        return record
    finally:
        conn.close()


def get_comparisons_for_analysis(analysis_id):
    """Return all job comparisons for a given analysis, newest first."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT * FROM job_comparisons
            WHERE analysis_id = ?
            ORDER BY id DESC
            """,
            (analysis_id,),
        ).fetchall()
        results = []
        for row in rows:
            item = dict(row)
            item["matched_skills"] = json.loads(item["matched_skills"])
            item["missing_skills"] = json.loads(item["missing_skills"])
            item["recommended_skills"] = json.loads(item["recommended_skills"])
            results.append(item)
        return results
    finally:
        conn.close()


def get_all_analyses():
    """Return summary list of all resume analyses, newest first."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT a.id, a.resume_id, a.candidate_name, a.email, a.overall_score,
                   a.skills_score, a.education_score, a.projects_score,
                   a.experience_score, a.certifications_score, a.formatting_score,
                   a.extracted_data, a.created_at, r.filename, r.file_type, r.word_count
            FROM analyses a
            JOIN resumes r ON a.resume_id = r.id
            ORDER BY a.id DESC
            """
        ).fetchall()
        items = []
        for row in rows:
            item = dict(row)
            extracted = json.loads(item.pop("extracted_data"))
            item["skills_count"] = len(extracted.get("technical_skills", []))
            item["top_skills"] = extracted.get("technical_skills", [])[:5]
            items.append(item)
        return items
    finally:
        conn.close()


def delete_analysis(analysis_id):
    """Delete an analysis and its parent resume (cascades to job_comparisons)."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT resume_id FROM analyses WHERE id = ?",
            (analysis_id,),
        ).fetchone()
        if not row:
            return False
        conn.execute("DELETE FROM resumes WHERE id = ?", (row["resume_id"],))
        conn.commit()
        return True
    finally:
        conn.close()


def get_dashboard_stats():
    """Aggregate statistics for the user dashboard."""
    conn = get_connection()
    try:
        summary = conn.execute(
            """
            SELECT COUNT(*) AS total_resumes,
                   COALESCE(AVG(overall_score), 0) AS average_score,
                   COALESCE(MAX(overall_score), 0) AS highest_score
            FROM analyses
            """
        ).fetchone()

        jd_count_row = conn.execute("SELECT COUNT(*) AS total_matches FROM job_comparisons").fetchone()

        rows = conn.execute("SELECT extracted_data FROM analyses").fetchall()
        skill_counts = {}
        for row in rows:
            data = json.loads(row["extracted_data"])
            for skill in data.get("technical_skills", []):
                skill_counts[skill] = skill_counts.get(skill, 0) + 1

        top_skills = sorted(skill_counts.items(), key=lambda x: (-x[1], x[0]))[:10]

        recent_rows = conn.execute(
            """
            SELECT a.id, a.candidate_name, a.overall_score, a.created_at,
                   r.filename, r.file_type
            FROM analyses a
            JOIN resumes r ON a.resume_id = r.id
            ORDER BY a.id DESC
            LIMIT 5
            """
        ).fetchall()

        return {
            "total_resumes": summary["total_resumes"],
            "average_score": round(summary["average_score"], 1),
            "highest_score": round(summary["highest_score"], 1),
            "total_matches": jd_count_row["total_matches"],
            "top_skills": [{"skill": k, "count": v} for k, v in top_skills],
            "recent_analyses": [dict(r) for r in recent_rows],
        }
    finally:
        conn.close()
