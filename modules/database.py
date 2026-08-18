"""
database.py — SQLite database helpers for storing resume analysis results.
"""

import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "resume_analyzer.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db():
    """Create tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            job_role TEXT NOT NULL,
            extracted_text TEXT,
            resume_score INTEGER,
            ats_score INTEGER,
            sections_found TEXT,
            matched_keywords TEXT,
            missing_keywords TEXT,
            suggestions TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_analysis(filename, job_role, extracted_text, resume_score, ats_score,
                  sections_found, matched_keywords, missing_keywords, suggestions):
    """Insert a new analysis record and return its ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO analyses
        (filename, job_role, extracted_text, resume_score, ats_score,
         sections_found, matched_keywords, missing_keywords, suggestions, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        filename,
        job_role,
        extracted_text,
        resume_score,
        ats_score,
        json.dumps(sections_found),
        json.dumps(matched_keywords),
        json.dumps(missing_keywords),
        json.dumps(suggestions),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    analysis_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return analysis_id


def get_analysis(analysis_id: int):
    """Retrieve an analysis record by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM analyses WHERE id = ?", (analysis_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        data = dict(row)
        # Deserialize JSON fields
        for field in ["sections_found", "matched_keywords", "missing_keywords", "suggestions"]:
            try:
                data[field] = json.loads(data[field])
            except Exception:
                data[field] = {}
        return data
    return None


def get_recent_analyses(limit=10):
    """Return the most recent analyses."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, filename, job_role, resume_score, ats_score, created_at FROM analyses ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]
