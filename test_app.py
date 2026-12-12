"""Automated unit and integration tests for AI Resume Analyzer."""

import io
import os
import tempfile
import unittest

# Use an isolated temporary database for testing
_TEMP_DB = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_TEMP_DB.close()
os.environ["DATABASE_PATH"] = _TEMP_DB.name

import database  # noqa: E402
from app import app  # noqa: E402
from create_samples import create_sample_docx, create_sample_pdf  # noqa: E402


class AIResumeAnalyzerTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database.init_db()
        cls.client = app.test_client()
        cls.pdf_path = create_sample_pdf()
        cls.docx_path = create_sample_docx()

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(_TEMP_DB.name):
            try:
                os.remove(_TEMP_DB.name)
            except OSError:
                pass

    def test_01_pages_load(self):
        for route in ["/", "/upload", "/analysis", "/job-match", "/history", "/about"]:
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200, f"Failed on {route}")

    def test_02_pdf_upload_and_analysis(self):
        with open(self.pdf_path, "rb") as f:
            resp = self.client.post(
                "/api/analyze",
                data={"resume": (f, "Aarav_Sharma_Sample_Resume.pdf")},
                content_type="multipart/form-data",
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertIn("Python", data["analysis"]["extracted_data"]["technical_skills"])
        self.assertIn("Scikit-learn", data["analysis"]["extracted_data"]["technical_skills"])
        self.assertGreater(data["scores"]["overall_score"], 60)
        self.__class__.pdf_analysis_id = data["analysis_id"]

    def test_03_docx_upload_and_analysis(self):
        with open(self.docx_path, "rb") as f:
            resp = self.client.post(
                "/api/analyze",
                data={"resume": (f, "Priya_Nair_Sample_Resume.docx")},
                content_type="multipart/form-data",
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertIn("React", data["analysis"]["extracted_data"]["technical_skills"])
        self.__class__.docx_analysis_id = data["analysis_id"]

    def test_04_job_description_matching_and_missing_skills(self):
        jd = (
            "Looking for a Python Backend Engineer with Flask, PostgreSQL, Docker, "
            "Kubernetes, AWS, and Scikit-learn experience."
        )
        resp = self.client.post(
            "/api/job-match",
            json={
                "analysis_id": self.pdf_analysis_id,
                "job_title": "Python Backend Engineer",
                "job_description": jd,
            },
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        match = data["match_result"]
        self.assertIn("Python", match["matched_skills"])
        self.assertIn("Kubernetes", match["missing_skills"])
        self.assertGreater(match["compatibility_score"], 0)

    def test_05_pdf_report_generation(self):
        resp = self.client.get(f"/api/report/{self.pdf_analysis_id}/pdf")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.mimetype, "application/pdf")
        self.assertTrue(resp.data.startswith(b"%PDF"))

    def test_06_history_and_delete(self):
        resp = self.client.get("/api/history")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertGreaterEqual(len(data["analyses"]), 2)

        del_resp = self.client.delete(f"/api/history/{self.docx_analysis_id}")
        self.assertEqual(del_resp.status_code, 200)
        self.assertTrue(del_resp.get_json()["success"])

    def test_07_invalid_and_corrupted_files(self):
        # Unsupported extension
        resp_txt = self.client.post(
            "/api/analyze",
            data={"resume": (io.BytesIO(b"hello world"), "notes.txt")},
            content_type="multipart/form-data",
        )
        self.assertEqual(resp_txt.status_code, 400)

        # Empty 0-byte PDF
        resp_empty = self.client.post(
            "/api/analyze",
            data={"resume": (io.BytesIO(b""), "empty.pdf")},
            content_type="multipart/form-data",
        )
        self.assertEqual(resp_empty.status_code, 400)

        # Corrupted PDF bytes
        resp_bad = self.client.post(
            "/api/analyze",
            data={"resume": (io.BytesIO(b"not a real pdf"), "corrupt.pdf")},
            content_type="multipart/form-data",
        )
        self.assertEqual(resp_bad.status_code, 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
