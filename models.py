import pickle
import os
from config import MODEL_PATHS
from exceptions import ModelLoadError
from logger import app_logger

class ModelManager:
    """Manages the loading and retrieval of ML models and preprocessing tools."""
    
    def __init__(self):
        self.models = {}
        self.vectorizer = None
        self.stemmer = None
        self.load_all()

    def _load_pickle(self, path, name):
        """Helper to safely load a pickle file."""
        if not os.path.exists(path):
            app_logger.error(f"Missing file for {name} at {path}")
            return None
            
        try:
            with open(path, 'rb') as f:
                obj = pickle.load(f)
                app_logger.info(f"Successfully loaded {name}")
                return obj
        except Exception as e:
            app_logger.error(f"Failed to load {name} from {path}. Error: {e}")
            return None

    def load_all(self):
        """Loads all configured models and tools."""
        self.vectorizer = self._load_pickle(MODEL_PATHS['vectorizer'], 'Vectorizer')
        self.stemmer = self._load_pickle(MODEL_PATHS['stemmer'], 'Stemmer')
        
        # Load models dynamically based on config
        for model_key in ["RFC", "DTC", "MNB"]:
            model = self._load_pickle(MODEL_PATHS.get(model_key), model_key)
            if model is not None:
                self.models[model_key] = model

    def is_ready(self):
        """Checks if minimum requirements (vectorizer, stemmer, and at least one model) are met."""
        if self.vectorizer is None or self.stemmer is None:
            return False
        if not self.models:
            return False
        return True

    def get_available_models(self):
        """Returns the keys of successfully loaded models."""
        return list(self.models.keys())
