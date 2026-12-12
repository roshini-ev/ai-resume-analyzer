"""Generate fictional sample PDF and DOCX resumes for testing and demonstration."""

import os
import docx
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_DIR = os.path.join(BASE_DIR, "sample_resumes")
os.makedirs(SAMPLE_DIR, exist_ok=True)

PDF_RESUME_LINES = [
    ("Aarav Sharma", "Heading1"),
    ("aarav.sharma@example.com | +91-9876543210 | linkedin.com/in/aarav-sharma | github.com/aaravsharma", "Normal"),
    ("Professional Summary", "Heading2"),
    ("Final-year B.Tech Computer Science student skilled in Python, Machine Learning, Flask, and SQL. Built end-to-end NLP and full-stack web projects with measurable performance gains.", "Normal"),
    ("Education", "Heading2"),
    ("B.Tech in Computer Science & Engineering, ABC Institute of Technology (2022 - 2026) | CGPA: 8.7", "Normal"),
    ("12th Senior Secondary, National Public School (2022) | Percentage: 92%", "Normal"),
    ("Technical Skills", "Heading2"),
    ("Programming Languages: Python, Java, C++, JavaScript, SQL", "Normal"),
    ("Web & Frameworks: HTML5, CSS3, Flask, React, REST API, Bootstrap", "Normal"),
    ("Data Science & AI/ML: Scikit-learn, Pandas, NumPy, NLP, Machine Learning, TensorFlow", "Normal"),
    ("Databases & Tools: SQLite, PostgreSQL, Git, GitHub, Docker, Linux", "Normal"),
    ("Projects", "Heading2"),
    ("AI Resume Analyzer | Python, Flask, Scikit-learn, PyMuPDF", "Normal"),
    ("- Built a web application that extracts skills and computes TF-IDF job compatibility with 90% accuracy.", "Normal"),
    ("- Automated PDF report generation, reducing manual resume review time by 45%.", "Normal"),
    ("Smart Campus Attendance System | Python, OpenCV, SQLite", "Normal"),
    ("- Implemented real-time face recognition pipeline supporting 200+ student records.", "Normal"),
    ("Experience", "Heading2"),
    ("Software Engineering Intern, TechNova Solutions (May 2025 - Jul 2025)", "Normal"),
    ("- Developed REST API endpoints in Flask and optimized SQL queries, improving response latency by 30%.", "Normal"),
    ("- Collaborated in an Agile team of 5 engineers using Git and GitHub.", "Normal"),
    ("Certifications", "Heading2"),
    ("- Machine Learning Specialization - Coursera", "Normal"),
    ("- AWS Cloud Practitioner Essentials", "Normal"),
    ("Achievements", "Heading2"),
    ("- 1st Place Winner, Smart College Hackathon 2025 among 40+ teams", "Normal"),
]


def create_sample_pdf():
    path = os.path.join(SAMPLE_DIR, "Aarav_Sharma_Sample_Resume.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    for text, style_name in PDF_RESUME_LINES:
        story.append(Paragraph(text, styles[style_name]))
        story.append(Spacer(1, 4))
    doc.build(story)
    return path


def create_sample_docx():
    path = os.path.join(SAMPLE_DIR, "Priya_Nair_Sample_Resume.docx")
    doc = docx.Document()
    doc.add_heading("Priya Nair", level=1)
    doc.add_paragraph("priya.nair@example.com | +91-9123456780 | github.com/priyanair")

    doc.add_heading("Education", level=2)
    doc.add_paragraph("B.E. in Information Technology, XYZ Engineering College (2023 - 2027) | CGPA: 8.2")

    doc.add_heading("Technical Skills", level=2)
    doc.add_paragraph("Python, JavaScript, HTML5, CSS3, React, Node.js, MySQL, Git")

    doc.add_heading("Projects", level=2)
    doc.add_paragraph("Student Task Tracker | React, Node.js, MySQL")
    doc.add_paragraph("- Created a responsive task management app for 150+ students.")

    doc.add_heading("Certifications", level=2)
    doc.add_paragraph("- Python for Everybody - Coursera")
    doc.save(path)
    return path


if __name__ == "__main__":
    p1 = create_sample_pdf()
    p2 = create_sample_docx()
    print(f"Created sample PDF: {p1}")
    print(f"Created sample DOCX: {p2}")
