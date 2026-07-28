import os

# Base directory of the project
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Model configurations
MODEL_PATHS = {
    "RFC": os.path.join(BASE_DIR, "RFC.pkl"),
    "DTC": os.path.join(BASE_DIR, "DTC.pkl"),
    "MNB": os.path.join(BASE_DIR, "MNB.pkl"),
    "vectorizer": os.path.join(BASE_DIR, "vectorizer.pkl"),
    "stemmer": os.path.join(BASE_DIR, "stemmer.pkl")
}

# Prediction settings
ENSEMBLE_WEIGHTS = {
    "RFC": 0.4,
    "MNB": 0.4,
    "DTC": 0.2
}

CONFIDENCE_THRESHOLDS = {
    "Low": 0.55,
    "Medium": 0.70,
    "High": 0.85,
    "Very High": 0.95
}

# Spam heuristic keywords
SPAM_KEYWORDS = {
    "urgency": ["urgent", "immediate", "act now", "action required", "limited time", "hurry", "expire"],
    "financial": ["free", "win", "winner", "prize", "cash", "offer", "buy", "purchase", "claim", "discount", "credit", "loan", "guarantee", "risk-free", "bank", "account", "billing"],
    "crypto": ["bitcoin", "crypto", "wallet", "blockchain", "eth", "ethereum", "investment", "roi"],
    "phishing": ["confirm", "verify", "update", "login", "password", "security", "suspended", "locked", "click here", "link"]
}

SUSPICIOUS_DOMAINS = [".xyz", ".top", ".info", ".club", ".biz"]
