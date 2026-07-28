from config import ENSEMBLE_WEIGHTS, CONFIDENCE_THRESHOLDS
from logger import app_logger

class Predictor:
    """Handles making predictions and combining them using a weighted ensemble."""
    
    def __init__(self, model_manager):
        self.model_manager = model_manager
        
    def predict(self, text, processed_text, heuristic_findings):
        """
        Takes raw text, processed text, and heuristic findings.
        Returns prediction details, confidence, and explainability.
        """
        # Vectorize text
        try:
            input_vector = self.model_manager.vectorizer.transform([processed_text]).toarray()
        except Exception as e:
            app_logger.error(f"Vectorization failed: {e}")
            return None
            
        predictions = {}
        weighted_spam_prob = 0.0
        total_weight = 0.0
        
        # Collect predictions from available models
        for model_name, model in self.model_manager.models.items():
            try:
                pred = model.predict(input_vector)[0]
                proba = model.predict_proba(input_vector)[0]
                
                predictions[model_name] = {
                    "prediction": int(pred),
                    "probability_spam": float(proba[1]),
                    "probability_ham": float(proba[0])
                }
                
                # Apply weights
                weight = ENSEMBLE_WEIGHTS.get(model_name, 0.3)
                weighted_spam_prob += proba[1] * weight
                total_weight += weight
                
            except Exception as e:
                app_logger.error(f"Prediction failed for {model_name}: {e}")
        
        if total_weight == 0:
            return None
            
        # Final combined probability
        final_spam_prob = weighted_spam_prob / total_weight
        
        # Incorporate heuristic score slightly to boost/penalize probability
        final_spam_prob = min(1.0, final_spam_prob + (heuristic_findings.get("heuristic_score", 0) * 0.1))
        
        is_spam = final_spam_prob > 0.5
        
        # Determine confidence level
        confidence_level = "Low"
        for level, threshold in CONFIDENCE_THRESHOLDS.items():
            confidence_val = final_spam_prob if is_spam else (1.0 - final_spam_prob)
            if confidence_val >= threshold:
                confidence_level = level
                
        result = {
            "is_spam": is_spam,
            "final_spam_probability": final_spam_prob,
            "confidence_level": confidence_level,
            "model_details": predictions,
            "explainability": self._generate_explainability(is_spam, final_spam_prob, heuristic_findings, predictions)
        }
        
        return result
        
    def _generate_explainability(self, is_spam, spam_prob, findings, predictions):
        """Generates a text report explaining the decision."""
        reasons = []
        
        if findings.get("urgency_words"):
            reasons.append(f"Contains urgency words: {', '.join(set(findings['urgency_words']))}")
        if findings.get("financial_words"):
            reasons.append(f"Contains financial/offer words: {', '.join(set(findings['financial_words']))}")
        if findings.get("crypto_words"):
            reasons.append(f"Contains cryptocurrency references: {', '.join(set(findings['crypto_words']))}")
        if findings.get("phishing_words"):
            reasons.append(f"Contains typical phishing prompts: {', '.join(set(findings['phishing_words']))}")
        if findings.get("suspicious_domains"):
            reasons.append(f"Contains suspicious domain extensions: {', '.join(set(findings['suspicious_domains']))}")
        if findings.get("repeated_punctuation"):
            reasons.append("Uses excessive repeated punctuation (e.g., !!! or ???)")
        if findings.get("excessive_caps"):
            reasons.append("Uses excessive capitalization.")
            
        if not reasons:
            if is_spam:
                reasons.append("Machine learning models detected strong spam patterns in the text structure, even without obvious trigger words.")
            else:
                reasons.append("No significant spam indicators found.")
                
        return reasons
