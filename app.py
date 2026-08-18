"""
app.py — Flask entry point for Smart Resume Analyzer.
"""

import os
from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from werkzeug.utils import secure_filename

from modules.parser import extract_text, extract_sections
from modules.scorer import score_resume, get_score_label
from modules.ats_checker import check_ats, get_available_roles
from modules.feedback import generate_feedback
from modules.database import initialize_db, save_analysis, get_analysis, get_recent_analyses

app = Flask(__name__)
app.secret_key = "smartresume_secret_2024"

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
ALLOWED_EXTENSIONS = {"pdf", "docx", "doc"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB max

# Initialize database on startup
initialize_db()


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ── Routes ─────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    roles = get_available_roles()
    recent = get_recent_analyses(limit=5)
    return render_template("index.html", roles=roles, recent=recent)


@app.route("/upload", methods=["POST"])
def upload():
    """Handle resume file upload and trigger analysis pipeline."""
    if "resume" not in request.files:
        flash("No file selected.", "error")
        return redirect(url_for("index"))

    file = request.files["resume"]
    job_role = request.form.get("job_role", "Web Developer")

    if file.filename == "":
        flash("No file selected.", "error")
        return redirect(url_for("index"))

    if not allowed_file(file.filename):
        flash("Invalid file type. Please upload a PDF or DOCX file.", "error")
        return redirect(url_for("index"))

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)

    # ── Analysis Pipeline ──
    try:
        # Step 1: Extract text
        extracted_text = extract_text(filepath)

        # Step 2: Detect sections
        sections_found = extract_sections(extracted_text)

        # Step 3: Score resume
        score_result = score_resume(extracted_text, sections_found)
        resume_score = score_result["total_score"]

        # Step 4: ATS keyword check
        ats_result = check_ats(extracted_text, job_role)
        ats_score = ats_result["ats_score"]

        # Step 5: Generate feedback
        suggestions = generate_feedback(sections_found, score_result, ats_result, job_role)

        # Step 6: Save to database
        analysis_id = save_analysis(
            filename=filename,
            job_role=job_role,
            extracted_text=extracted_text[:5000],  # Store first 5000 chars
            resume_score=resume_score,
            ats_score=ats_score,
            sections_found=sections_found,
            matched_keywords=ats_result["matched_keywords"],
            missing_keywords=ats_result["missing_keywords"],
            suggestions=[s["title"] for s in suggestions]
        )

        return redirect(url_for("dashboard", analysis_id=analysis_id))

    except Exception as e:
        flash(f"Analysis failed: {str(e)}", "error")
        return redirect(url_for("index"))


@app.route("/dashboard/<int:analysis_id>")
def dashboard(analysis_id: int):
    """Display the analysis results dashboard."""
    data = get_analysis(analysis_id)
    if not data:
        flash("Analysis not found.", "error")
        return redirect(url_for("index"))

    roles = get_available_roles()

    # Re-run full analysis to get rich objects (not just stored titles)
    extracted_text = data.get("extracted_text", "")
    job_role = data.get("job_role", "Web Developer")
    sections_found = data.get("sections_found", {})

    score_result = score_resume(extracted_text, sections_found)
    ats_result = check_ats(extracted_text, job_role)
    suggestions = generate_feedback(sections_found, score_result, ats_result, job_role)

    score_label = get_score_label(data["resume_score"])

    return render_template(
        "dashboard.html",
        data=data,
        score_result=score_result,
        ats_result=ats_result,
        suggestions=suggestions,
        score_label=score_label,
        roles=roles
    )


@app.route("/api/recent")
def api_recent():
    """API endpoint: return recent analyses as JSON."""
    return jsonify(get_recent_analyses(10))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
