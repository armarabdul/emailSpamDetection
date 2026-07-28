class SpamDetectorError(Exception):
    """Base class for exceptions in this module."""
    pass

class ModelLoadError(SpamDetectorError):
    """Exception raised for errors in loading machine learning models."""
    def __init__(self, message="Error loading model file."):
        self.message = message
        super().__init__(self.message)

class InputValidationError(SpamDetectorError):
    """Exception raised for invalid user input."""
    def __init__(self, message="Invalid input provided."):
        self.message = message
        super().__init__(self.message)

class PreprocessingError(SpamDetectorError):
    """Exception raised for errors during text preprocessing."""
    def __init__(self, message="Error during text preprocessing."):
        self.message = message
        super().__init__(self.message)
