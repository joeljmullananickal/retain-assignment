import re
import bcrypt
import logging
from email_validator import validate_email, EmailNotValidError
from typing import Dict, Any, Optional, Tuple
from config import Config

logger = logging.getLogger(__name__)

class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    try:
        salt = bcrypt.gensalt(rounds=Config.PASSWORD_SALT_ROUNDS)
        password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
        return password_hash.decode('utf-8')
    except Exception as e:
        logger.error(f"Error hashing password: {e}")
        raise

def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against its hash"""
    try:
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    except Exception as e:
        logger.error(f"Error verifying password: {e}")
        return False

def validate_email_format(email: str) -> str:
    """Validate and normalize email format"""
    try:
        validated_email = validate_email(email, check_deliverability=False)
        return validated_email.normalized
    except EmailNotValidError as e:
        raise ValidationError(f"Invalid email format: {e}")

def validate_name(name: str) -> str:
    """Validate user name"""
    if not name or not name.strip():
        raise ValidationError("Name is required")
    
    name = name.strip()
    if len(name) < 2:
        raise ValidationError("Name must be at least 2 characters long")
    
    if len(name) > 100:
        raise ValidationError("Name must be less than 100 characters")
    
    # Check for valid characters (letters, spaces, hyphens, apostrophes)
    if not re.match(r"^[a-zA-Z\s\-']+$", name):
        raise ValidationError("Name can only contain letters, spaces, hyphens, and apostrophes")
    
    return name

def validate_password(password: str) -> str:
    """Validate password strength"""
    if not password:
        raise ValidationError("Password is required")
    
    if len(password) < 8:
        raise ValidationError("Password must be at least 8 characters long")
    
    if len(password) > 128:
        raise ValidationError("Password must be less than 128 characters")
    
    # Check for at least one letter and one number
    if not re.search(r"[a-zA-Z]", password):
        raise ValidationError("Password must contain at least one letter")
    
    if not re.search(r"\d", password):
        raise ValidationError("Password must contain at least one number")
    
    return password

def validate_user_data(data: Dict[str, Any], required_fields: list = None) -> Dict[str, Any]:
    """Validate user data for creation/update"""
    if not isinstance(data, dict):
        raise ValidationError("Invalid data format")
    
    validated_data = {}
    
    # Validate name if provided
    if 'name' in data:
        validated_data['name'] = validate_name(data['name'])
    
    # Validate email if provided
    if 'email' in data:
        validated_data['email'] = validate_email_format(data['email'])
    
    # Validate password if provided
    if 'password' in data:
        validated_data['password'] = validate_password(data['password'])
    
    # Check required fields
    if required_fields:
        missing_fields = [field for field in required_fields if field not in validated_data]
        if missing_fields:
            raise ValidationError(f"Missing required fields: {', '.join(missing_fields)}")
    
    return validated_data

def sanitize_input(text: str) -> str:
    """Basic input sanitization"""
    if not text:
        return ""
    
    # Remove potentially dangerous characters
    sanitized = re.sub(r'[<>"\']', '', text)
    return sanitized.strip()

def create_error_response(message: str, status_code: int = 400) -> Tuple[Dict[str, Any], int]:
    """Create standardized error response"""
    return {
        'error': True,
        'message': message,
        'status_code': status_code
    }, status_code

def create_success_response(data: Any = None, message: str = "Success") -> Tuple[Dict[str, Any], int]:
    """Create standardized success response"""
    response = {
        'error': False,
        'message': message
    }
    
    if data is not None:
        response['data'] = data
    
    return response, 200 