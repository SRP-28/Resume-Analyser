"""
ats_checker.py — ATS keyword matching engine for various job roles.
"""

import re

# Role-specific keyword lists
ROLE_KEYWORDS = {
    "Data Analyst": [
        "sql", "python", "excel", "power bi", "tableau", "data visualization",
        "statistics", "pandas", "numpy", "r", "data cleaning", "etl",
        "reporting", "dashboard", "business intelligence", "data mining",
        "regression", "pivot table", "vlookup", "data analysis", "matplotlib",
        "seaborn", "microsoft excel", "google sheets", "mysql", "postgresql",
        "data wrangling", "hypothesis testing", "a/b testing"
    ],
    "Web Developer": [
        "html", "css", "javascript", "react", "node.js", "express", "rest api",
        "git", "responsive design", "bootstrap", "jquery", "typescript",
        "vue.js", "angular", "mongodb", "mysql", "postgresql", "php",
        "sass", "webpack", "next.js", "api", "json", "ajax", "frontend",
        "backend", "full stack", "github", "npm", "http", "web development"
    ],
    "AI Engineer": [
        "python", "tensorflow", "pytorch", "machine learning", "deep learning",
        "neural network", "nlp", "computer vision", "scikit-learn", "pandas",
        "numpy", "data preprocessing", "model training", "model deployment",
        "opencv", "bert", "transformer", "keras", "feature engineering",
        "mlops", "hugging face", "llm", "regression", "classification",
        "clustering", "reinforcement learning", "data pipeline", "gpu"
    ],
    "Cloud Engineer": [
        "aws", "azure", "gcp", "docker", "kubernetes", "ci/cd", "jenkins",
        "terraform", "linux", "networking", "devops", "cloud architecture",
        "microservices", "serverless", "load balancing", "s3", "ec2",
        "lambda", "cloudformation", "ansible", "monitoring", "security",
        "infrastructure", "bash", "shell scripting", "nginx", "redis",
        "kafka", "prometheus", "grafana", "helm", "cloud computing"
    ]
}


def check_ats(text: str, job_role: str) -> dict:
    """
    Match resume text against ATS keywords for the given role.
    Returns matched keywords, missing keywords, and ATS score (%).
    """
    if job_role not in ROLE_KEYWORDS:
        return {
            "ats_score": 0,
            "matched_keywords": [],
            "missing_keywords": [],
            "total_keywords": 0,
            "error": f"Unknown role: {job_role}"
        }

    text_lower = text.lower()
    # Normalize text: replace hyphens/dots with spaces for better matching
    text_normalized = re.sub(r'[\.\-/]', ' ', text_lower)

    keywords = ROLE_KEYWORDS[job_role]
    matched = []
    missing = []

    for kw in keywords:
        kw_normalized = re.sub(r'[\.\-/]', ' ', kw.lower())
        # Check if keyword (multi-word aware) appears in text
        pattern = r'\b' + re.escape(kw_normalized) + r'\b'
        if re.search(pattern, text_normalized):
            matched.append(kw)
        else:
            missing.append(kw)

    total = len(keywords)
    score = round((len(matched) / total) * 100) if total > 0 else 0

    return {
        "ats_score": score,
        "matched_keywords": matched,
        "missing_keywords": missing,
        "total_keywords": total
    }


def get_available_roles() -> list:
    """Return the list of supported job roles."""
    return list(ROLE_KEYWORDS.keys())
