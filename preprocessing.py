import re
import nltk
from nltk.corpus import stopwords
from exceptions import PreprocessingError
from logger import app_logger

# Ensure stopwords are downloaded
try:
    _stopwords = set(stopwords.words('english'))
except Exception:
    app_logger.info("Downloading NLTK stopwords...")
    nltk.download('stopwords', quiet=True)
    _stopwords = set(stopwords.words('english'))

def clean_text(text, stemmer):
    """
    Cleans and preprocesses the input text.
    - Removes non-alphabetical characters
    - Converts to lowercase
    - Removes stopwords
    - Applies stemming
    """
    try:
        # Remove non-alphabet characters
        review = re.sub('[^a-zA-Z]', ' ', text)
        review = review.lower()
        words = review.split()
        
        # Stem and remove stopwords
        processed_words = [stemmer.stem(word) for word in words if word not in _stopwords]
        return ' '.join(processed_words)
    except Exception as e:
        app_logger.error(f"Preprocessing error: {e}")
        raise PreprocessingError(f"Failed to preprocess text: {str(e)}")
