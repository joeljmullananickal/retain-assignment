import logging
import json
from flask import Flask, request, jsonify
from database import DatabaseManager
from models import UserService
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize database and services
db_manager = DatabaseManager()
user_service = UserService(db_manager)

# Initialize database immediately
try:
    db_manager.init_database()
    logger.info("Database initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize database: {e}")
    raise

@app.route('/')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'User Management System API',
        'version': '2.0.0'
    }), 200

@app.route('/users', methods=['GET'])
def get_all_users():
    """Get all users"""
    response, status_code = user_service.get_all_users()
    return jsonify(response), status_code

@app.route('/user/<user_id>', methods=['GET'])
def get_user(user_id):
    """Get specific user by ID"""
    response, status_code = user_service.get_user_by_id(user_id)
    return jsonify(response), status_code

@app.route('/users', methods=['POST'])
def create_user():
    """Create a new user"""
    try:
        # Parse JSON data
        if not request.is_json:
            return jsonify({
                'error': True,
                'message': 'Content-Type must be application/json'
            }), 400
        
        user_data = request.get_json()
        if not user_data:
            return jsonify({
                'error': True,
                'message': 'No data provided'
            }), 400
        
        result = user_service.create_user(user_data)
        if isinstance(result, tuple):
            response, status_code = result
        else:
            response, status_code = result, 201
        return jsonify(response), status_code
    
    except json.JSONDecodeError:
        return jsonify({
            'error': True,
            'message': 'Invalid JSON format'
        }), 400
    except Exception as e:
        logger.error(f"Unexpected error in create_user: {e}")
        return jsonify({
            'error': True,
            'message': 'Internal server error'
        }), 500

@app.route('/user/<user_id>', methods=['PUT'])
def update_user(user_id):
    """Update user information"""
    try:
        # Parse JSON data
        if not request.is_json:
            return jsonify({
                'error': True,
                'message': 'Content-Type must be application/json'
            }), 400
        
        user_data = request.get_json()
        if not user_data:
            return jsonify({
                'error': True,
                'message': 'No data provided'
            }), 400
        
        response, status_code = user_service.update_user(user_id, user_data)
        return jsonify(response), status_code
    
    except json.JSONDecodeError:
        return jsonify({
            'error': True,
            'message': 'Invalid JSON format'
        }), 400
    except Exception as e:
        logger.error(f"Unexpected error in update_user: {e}")
        return jsonify({
            'error': True,
            'message': 'Internal server error'
        }), 500

@app.route('/user/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete user"""
    response, status_code = user_service.delete_user(user_id)
    return jsonify(response), status_code

@app.route('/search', methods=['GET'])
def search_users():
    """Search users by name"""
    name = request.args.get('name')
    response, status_code = user_service.search_users(name)
    return jsonify(response), status_code

@app.route('/login', methods=['POST'])
def login():
    """User login"""
    try:
        # Parse JSON data
        if not request.is_json:
            return jsonify({
                'error': True,
                'message': 'Content-Type must be application/json'
            }), 400
        
        login_data = request.get_json()
        if not login_data:
            return jsonify({
                'error': True,
                'message': 'No data provided'
            }), 400
        
        email = login_data.get('email')
        password = login_data.get('password')
        
        response, status_code = user_service.login_user(email, password)
        return jsonify(response), status_code
    
    except json.JSONDecodeError:
        return jsonify({
            'error': True,
            'message': 'Invalid JSON format'
        }), 400
    except Exception as e:
        logger.error(f"Unexpected error in login: {e}")
        return jsonify({
            'error': True,
            'message': 'Internal server error'
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'error': True,
        'message': 'Endpoint not found'
    }), 404

@app.errorhandler(405)
def method_not_allowed(error):
    """Handle 405 errors"""
    return jsonify({
        'error': True,
        'message': 'Method not allowed'
    }), 405

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return jsonify({
        'error': True,
        'message': 'Internal server error'
    }), 500

if __name__ == '__main__':
    logger.info(f"Starting User Management API on {Config.HOST}:{Config.PORT}")
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )