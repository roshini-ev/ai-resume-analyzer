"""Flask application entrypoint and REST API routes for AI Resume Analyzer."""

import os
import uuid

from flask import Flask, jsonify, render_template, request, send_file
from werkzeug.utils import secure_filename

import database
from analyzer import analyze_resume_text
from job_matcher import match_job_description
from recommendations import generate_recommendations
from report_generator import generate_pdf_report
from resume_parser import ResumeParseError, parse_resume
from scorer import score_resume

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
REPORTS_FOLDER = os.path.join(BASE_DIR, "reports")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REPORTS_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024  # 6 MB hard cap for request body

database.init_db()


# ---------------------------------------------------------------------------
# Page Routes (6 SaaS Pages)
# ---------------------------------------------------------------------------

@app.route("/")
def dashboard_page():
    return render_template("dashboard.html", active_page="dashboard")


@app.route("/upload")
def upload_page():
    return render_template("upload.html", active_page="upload")


@app.route("/analysis")
@app.route("/analysis/<int:analysis_id>")
def analysis_page(analysis_id=None):
    if analysis_id is None:
        all_items = database.get_all_analyses()
        if all_items:
            analysis_id = all_items[0]["id"]
    return render_template("analysis.html", active_page="analysis", analysis_id=analysis_id)


@app.route("/job-match")
def job_match_page():
    analysis_id = request.args.get("analysis_id", type=int)
    return render_template("job_match.html", active_page="job_match", analysis_id=analysis_id)


@app.route("/history")
def history_page():
    return render_template("history.html", active_page="history")


@app.route("/about")
def about_page():
    return render_template("about.html", active_page="about")


# ---------------------------------------------------------------------------
# API Endpoints
# ---------------------------------------------------------------------------

@app.route("/api/dashboard", methods=["GET"])
def api_dashboard():
    stats = database.get_dashboard_stats()
    return jsonify({"success": True, "stats": stats})


@app.route("/api/analyze", methods=["POST"])
def api_analyze_resume():
    if "resume" not in request.files:
        return jsonify({"success": False, "error": "No file part in the request."}), 400

    file = request.files["resume"]
    original_filename = file.filename or ""
    if not original_filename.strip():
        return jsonify({"success": False, "error": "Please select a PDF or DOCX resume file."}), 400

    safe_name = secure_filename(original_filename) or "resume"
    temp_name = f"{uuid.uuid4().hex}_{safe_name}"
    temp_path = os.path.join(UPLOAD_FOLDER, temp_name)

    try:
        file.save(temp_path)
        parsed = parse_resume(temp_path, original_filename)
        extracted_data = analyze_resume_text(parsed["text"])
        scores = score_resume(extracted_data)
        recs = generate_recommendations(extracted_data, scores)

        analysis_id = database.save_resume_and_analysis(
            filename=original_filename,
            file_type=parsed["file_type"],
            file_size=parsed["file_size"],
            raw_text=parsed["text"],
            word_count=parsed["word_count"],
            extracted_data=extracted_data,
            scores=scores,
            recommendations=recs,
        )

        record = database.get_analysis_by_id(analysis_id)
        return jsonify(
            {
                "success": True,
                "analysis_id": analysis_id,
                "extracted_text": parsed["text"],
                "scores": scores,
                "analysis": record,
            }
        )
    except ResumeParseError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"success": False, "error": f"Analysis failed: {exc}"}), 500
    finally:
        # Privacy & hygiene: never leave uploaded resumes on disk permanently
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass


@app.route("/api/analysis/<int:analysis_id>", methods=["GET"])
def api_get_analysis(analysis_id):
    record = database.get_analysis_by_id(analysis_id)
    if not record:
        return jsonify({"success": False, "error": "Analysis record not found."}), 404
    scores = score_resume(record["extracted_data"])
    comparisons = database.get_comparisons_for_analysis(analysis_id)
    return jsonify(
        {
            "success": True,
            "analysis": record,
            "scores": scores,
            "comparisons": comparisons,
        }
    )


@app.route("/api/job-match", methods=["POST"])
def api_job_match():
    payload = request.get_json(silent=True) or {}
    analysis_id = payload.get("analysis_id")
    job_title = (payload.get("job_title") or "Target Role").strip()
    job_description = (payload.get("job_description") or "").strip()

    if not analysis_id:
        return jsonify({"success": False, "error": "Please select a resume analysis first."}), 400
    if len(job_description) < 20:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Please paste a job description (at least 20 characters).",
                }
            ),
            400,
        )

    record = database.get_analysis_by_id(int(analysis_id))
    if not record:
        return jsonify({"success": False, "error": "Selected resume analysis was not found."}), 404

    resume_skills = record["extracted_data"].get("technical_skills", [])
    match_result = match_job_description(record["raw_text"], resume_skills, job_description)
    comparison_id = database.save_job_comparison(
        analysis_id=record["id"],
        job_title=job_title,
        job_description=job_description,
        match_result=match_result,
    )

    return jsonify(
        {
            "success": True,
            "comparison_id": comparison_id,
            "match_result": match_result,
        }
    )


@app.route("/api/history", methods=["GET"])
def api_history():
    items = database.get_all_analyses()
    return jsonify({"success": True, "analyses": items})


@app.route("/api/history/<int:analysis_id>", methods=["DELETE"])
def api_delete_history(analysis_id):
    deleted = database.delete_analysis(analysis_id)
    if not deleted:
        return jsonify({"success": False, "error": "Record not found."}), 404
    return jsonify({"success": True, "message": "Analysis record deleted."})


@app.route("/api/report/<int:analysis_id>/pdf", methods=["GET"])
def api_download_pdf_report(analysis_id):
    record = database.get_analysis_by_id(analysis_id)
    if not record:
        return jsonify({"success": False, "error": "Analysis record not found."}), 404
    comparisons = database.get_comparisons_for_analysis(analysis_id)

    pdf_filename = f"resume_report_{analysis_id}.pdf"
    pdf_path = os.path.join(REPORTS_FOLDER, pdf_filename)
    generate_pdf_report(record, comparisons, pdf_path)

    return send_file(
        pdf_path,
        as_attachment=True,
        download_name=f"AI_Resume_Report_{analysis_id}.pdf",
        mimetype="application/pdf",
    )


@app.errorhandler(413)
def handle_file_too_large(_err):
    return jsonify({"success": False, "error": "File exceeds the maximum allowed size (5 MB)."}), 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
