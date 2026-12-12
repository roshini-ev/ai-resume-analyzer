# AI Resume Analyzer (ResumeIQ)

A complete, local-first AI-powered Resume Analyzer web application built with **Python Flask**, **PyMuPDF**, **python-docx**, **Scikit-learn**, **SQLite**, **Chart.js**, and **ReportLab**.

## Features

- **Dashboard**: Total resumes analyzed, average/highest score, most frequently detected skills chart, and recent analysis history.
- **Drag-and-Drop Resume Upload**: Supports `.pdf` and `.docx` files up to 5 MB with validation, automatic text extraction, and immediate file cleanup after parsing.
- **AI/NLP Resume Analysis**: Extracts personal info, education, technical skills, programming languages, projects, internships/experience, certifications, and achievements.
- **100-Point Resume Scoring**: Transparent breakdown across Skills (25), Projects (20), Experience (20), Education (15), Certifications (10), and Formatting (10) with an indicative assessment disclaimer.
- **Job Description Matching**: Uses **TF-IDF + Cosine Similarity** and skill-set comparison to compute compatibility percentage, matched skills, missing skills, and learning suggestions.
- **Actionable Recommendations**: Generates prioritized improvement tips for missing sections, weak project descriptions, missing metrics, and formatting.
- **Analysis History & PDF Reports**: Persist results in SQLite, search/delete past records, and download formatted PDF reports.

## Project Structure

```text
ai-resume-analyzer/
  app.py
  database.py
  resume_parser.py
  analyzer.py
  scorer.py
  job_matcher.py
  recommendations.py
  report_generator.py
  create_samples.py
  test_app.py
  requirements.txt
  render.yaml
  templates/
  static/
    css/
    js/
    images/
  sample_resumes/
  uploads/
  reports/
```

## Local Installation (Windows)

```powershell
cd "ai-resume-analyzer"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python create_samples.py
python app.py
```

Open `http://127.0.0.1:5000` in your browser. Sample resumes are available in `sample_resumes/`.

## Running Tests

```powershell
.\.venv\Scripts\python.exe -m unittest test_app.py -v
```

## Deployment on Render

1. Push the `ai-resume-analyzer` repository to GitHub.
2. In Render, click **New +** -> **Blueprint** (to use `render.yaml`) or **Web Service**.
3. Set **Root Directory** (if in a subfolder) to `ai-resume-analyzer`.
4. **Build Command**: `pip install -r requirements.txt`
5. **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT`
6. Click **Deploy Web Service**.
