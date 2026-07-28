from exceptions import InputValidationError

def validate_input(text):
    """
    Validates user input.
    Raises InputValidationError if input is invalid.
    """
    if not text or not text.strip():
        raise InputValidationError("Message cannot be empty.")
    
    if len(text) > 10000:
        raise InputValidationError("Message is too long. Please limit to 10,000 characters.")
    
    # Basic check for unsupported characters if needed (e.g., heavily encoded binary text)
    # For now, just ensuring it's a string
    if not isinstance(text, str):
        raise InputValidationError("Input must be a string.")
    
    return True
