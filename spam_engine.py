import re
from config import SPAM_KEYWORDS, SUSPICIOUS_DOMAINS
from logger import app_logger

class SpamEngine:
    """Performs heuristic analysis on text to find spam patterns."""

    @staticmethod
    def analyze_text(text):
        """
        Analyzes the text for various spam indicators.
        Returns a dictionary of findings.
        """
        findings = {
            "urgency_words": [],
            "financial_words": [],
            "crypto_words": [],
            "phishing_words": [],
            "suspicious_domains": [],
            "excessive_caps": False,
            "repeated_punctuation": False,
            "heuristic_score": 0
        }
        
        text_lower = text.lower()
        
        # Check keyword categories
        for category, words in SPAM_KEYWORDS.items():
            found = [word for word in words if re.search(r'\b' + re.escape(word) + r'\b', text_lower)]
            if found:
                findings[f"{category}_words"] = found
                findings["heuristic_score"] += len(found) * 0.1

        # Check suspicious domains
        found_domains = [domain for domain in SUSPICIOUS_DOMAINS if domain in text_lower]
        if found_domains:
            findings["suspicious_domains"] = found_domains
            findings["heuristic_score"] += 0.5 # High penalty for weird domains

        # Check excessive caps (e.g., more than 30% of alphabetical chars are uppercase)
        alpha_chars = [c for c in text if c.isalpha()]
        if alpha_chars:
            upper_ratio = sum(1 for c in alpha_chars if c.isupper()) / len(alpha_chars)
            if upper_ratio > 0.3 and len(alpha_chars) > 20:
                findings["excessive_caps"] = True
                findings["heuristic_score"] += 0.2

        # Check repeated punctuation (e.g., !!! or ???)
        if re.search(r'[!?]{3,}', text):
            findings["repeated_punctuation"] = True
            findings["heuristic_score"] += 0.2

        return findings

    @staticmethod
    def get_highlighted_html(text, findings):
        """Generates HTML with highlighted spam indicators."""
        all_words_to_highlight = (
            findings["urgency_words"] + 
            findings["financial_words"] + 
            findings["crypto_words"] + 
            findings["phishing_words"]
        )
        
        if not all_words_to_highlight:
            return f"<div style='padding: 10px; background: rgba(0,255,0,0.1); border-radius: 5px;'>No obvious spam keywords detected by heuristic engine.</div>"

        # Simple highlighting logic
        highlighted_text = text
        for word in set(all_words_to_highlight):
            pattern = re.compile(r'\b(' + re.escape(word) + r')\b', re.IGNORECASE)
            highlighted_text = pattern.sub(
                r"<span style='background-color: #ff4b4b; color: white; padding: 2px 4px; border-radius: 3px;'>\1</span>",
                highlighted_text
            )
            
        html = f"""
        <div style='padding: 15px; border-radius: 8px; background-color: rgba(255, 75, 75, 0.1); border-left: 5px solid #ff4b4b; line-height: 1.6;'>
            {highlighted_text}
        </div>
        """
        return html
