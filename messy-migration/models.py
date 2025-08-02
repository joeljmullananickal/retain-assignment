import logging
from typing import Optional, List, Dict, Any
from database import DatabaseManager
from utils import (
    hash_password, 
    verify_password, 
    validate_user_data, 
    ValidationError,
    create_error_response,
    create_success_response
)

logger = logging.getLogger(__name__)

class UserService:
    """Service class for user-related operations"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def get_all_users(self) -> tuple:
        """Get all users"""
        try:
            users = self.db.get_all_users()
            return create_success_response(users, "Users retrieved successfully")
        except Exception as e:
            logger.error(f"Error getting all users: {e}")
            return create_error_response("Failed to retrieve users", 500)
    
    def get_user_by_id(self, user_id: str) -> tuple:
        """Get user by ID"""
        try:
            # Validate user_id
            try:
                user_id_int = int(user_id)
                if user_id_int <= 0:
                    return create_error_response("Invalid user ID", 400)
            except ValueError:
                return create_error_response("Invalid user ID format", 400)
            
            user = self.db.get_user_by_id(user_id_int)
            if not user:
                return create_error_response("User not found", 404)
            
            return create_success_response(user, "User retrieved successfully")
        except Exception as e:
            logger.error(f"Error getting user {user_id}: {e}")
            return create_error_response("Failed to retrieve user", 500)
    
    def create_user(self, user_data: Dict[str, Any]) -> tuple:
        """Create a new user"""
        try:
            # Validate required fields
            validated_data = validate_user_data(user_data, ['name', 'email', 'password'])
            
            # Check if user already exists
            existing_user = self.db.get_user_by_email(validated_data['email'])
            if existing_user:
                return create_error_response("User with this email already exists", 409)
            
            # Hash password
            password_hash = hash_password(validated_data['password'])
            
            # Create user
            user_id = self.db.create_user(
                validated_data['name'],
                validated_data['email'],
                password_hash
            )
            
            # Get created user (without password)
            user = self.db.get_user_by_id(user_id)
            logger.info(f"User created successfully: {user_id}")
            
            response, _ = create_success_response(user, "User created successfully")
            return response, 201
        except ValidationError as e:
            return create_error_response(str(e), 400)
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return create_error_response("Failed to create user", 500)
    
    def update_user(self, user_id: str, user_data: Dict[str, Any]) -> tuple:
        """Update user information"""
        try:
            # Validate user_id
            try:
                user_id_int = int(user_id)
                if user_id_int <= 0:
                    return create_error_response("Invalid user ID", 400)
            except ValueError:
                return create_error_response("Invalid user ID format", 400)
            
            # Check if user exists
            existing_user = self.db.get_user_by_id(user_id_int)
            if not existing_user:
                return create_error_response("User not found", 404)
            
            # Validate update data
            validated_data = validate_user_data(user_data)
            if not validated_data:
                return create_error_response("No valid data provided for update", 400)
            
            # Check if email is being updated and if it already exists
            if 'email' in validated_data:
                email_user = self.db.get_user_by_email(validated_data['email'])
                if email_user and email_user['id'] != user_id_int:
                    return create_error_response("Email already in use by another user", 409)
            
            # Update user
            success = self.db.update_user(
                user_id_int,
                validated_data.get('name'),
                validated_data.get('email')
            )
            
            if not success:
                return create_error_response("Failed to update user", 500)
            
            # Get updated user
            updated_user = self.db.get_user_by_id(user_id_int)
            logger.info(f"User updated successfully: {user_id_int}")
            
            return create_success_response(updated_user, "User updated successfully")
        except ValidationError as e:
            return create_error_response(str(e), 400)
        except Exception as e:
            logger.error(f"Error updating user {user_id}: {e}")
            return create_error_response("Failed to update user", 500)
    
    def delete_user(self, user_id: str) -> tuple:
        """Delete user"""
        try:
            # Validate user_id
            try:
                user_id_int = int(user_id)
                if user_id_int <= 0:
                    return create_error_response("Invalid user ID", 400)
            except ValueError:
                return create_error_response("Invalid user ID format", 400)
            
            # Check if user exists
            existing_user = self.db.get_user_by_id(user_id_int)
            if not existing_user:
                return create_error_response("User not found", 404)
            
            # Delete user
            success = self.db.delete_user(user_id_int)
            if not success:
                return create_error_response("Failed to delete user", 500)
            
            logger.info(f"User deleted successfully: {user_id_int}")
            return create_success_response(None, "User deleted successfully")
        except Exception as e:
            logger.error(f"Error deleting user {user_id}: {e}")
            return create_error_response("Failed to delete user", 500)
    
    def search_users(self, name: str) -> tuple:
        """Search users by name"""
        try:
            if not name or not name.strip():
                return create_error_response("Search name is required", 400)
            
            users = self.db.search_users_by_name(name.strip())
            return create_success_response(users, f"Found {len(users)} users")
        except Exception as e:
            logger.error(f"Error searching users: {e}")
            return create_error_response("Failed to search users", 500)
    
    def login_user(self, email: str, password: str) -> tuple:
        """Authenticate user login"""
        try:
            if not email or not password:
                return create_error_response("Email and password are required", 400)
            
            # Get user by email
            user = self.db.get_user_by_email(email)
            if not user:
                return create_error_response("Invalid email or password", 401)
            
            # Verify password
            if not verify_password(password, user['password_hash']):
                return create_error_response("Invalid email or password", 401)
            
            # Remove password from response
            user_data = {k: v for k, v in user.items() if k != 'password_hash'}
            logger.info(f"User logged in successfully: {user['id']}")
            
            return create_success_response(user_data, "Login successful")
        except Exception as e:
            logger.error(f"Error during login: {e}")
            return create_error_response("Login failed", 500) 