import logging
from database import DatabaseManager
from utils import hash_password

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_database():
    """Initialize database with sample data"""
    try:
        db_manager = DatabaseManager()
        
        # Initialize database structure
        db_manager.init_database()
        logger.info("Database structure initialized")
        
        # Add sample users with hashed passwords
        sample_users = [
            {
                'name': 'John Doe',
                'email': 'john@example.com',
                'password': 'password123'
            },
            {
                'name': 'Jane Smith',
                'email': 'jane@example.com',
                'password': 'secret456'
            },
            {
                'name': 'Bob Johnson',
                'email': 'bob@example.com',
                'password': 'qwerty789'
            }
        ]
        
        for user_data in sample_users:
            try:
                # Hash password
                password_hash = hash_password(user_data['password'])
                
                # Create user
                user_id = db_manager.create_user(
                    user_data['name'],
                    user_data['email'],
                    password_hash
                )
                logger.info(f"Created sample user: {user_data['name']} (ID: {user_id})")
                
            except Exception as e:
                logger.warning(f"Failed to create sample user {user_data['name']}: {e}")
        
        logger.info("Database initialized with sample data successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

if __name__ == '__main__':
    init_database()