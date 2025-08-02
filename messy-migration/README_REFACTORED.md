# Refactored User Management API

## Overview

This is a completely refactored version of the legacy user management API. The codebase has been modernized with proper security, error handling, and best practices while maintaining all original functionality.

## Key Improvements

- ✅ **Security**: SQL injection prevention, password hashing, input validation
- ✅ **Architecture**: Proper separation of concerns, modular design
- ✅ **Error Handling**: Comprehensive error handling with proper HTTP status codes
- ✅ **Testing**: Complete test suite with pytest
- ✅ **Documentation**: Comprehensive code documentation and API documentation
- ✅ **Configuration**: Environment-based configuration management

## Project Structure

```
messy-migration/
├── app.py              # Main Flask application
├── config.py           # Configuration management
├── database.py         # Database operations
├── models.py           # Business logic layer
├── utils.py            # Utility functions
├── test_app.py         # Test suite
├── init_db.py          # Database initialization
├── requirements.txt    # Dependencies
├── CHANGES.md          # Detailed changes documentation
└── README_REFACTORED.md # This file
```

## Setup Instructions

### Prerequisites
- Python 3.8+
- pip

### Installation

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Initialize the database**:
   ```bash
   python init_db.py
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **The API will be available at**: `http://localhost:5000`

### Environment Configuration (Optional)

Create a `.env` file in the project root with the following variables:

```env
# Application Configuration
SECRET_KEY=your-secret-key-here-change-in-production
DEBUG=False
HOST=0.0.0.0
PORT=5000

# Database Configuration
DATABASE_PATH=users.db

# Security Settings
PASSWORD_SALT_ROUNDS=12
SESSION_TIMEOUT=3600
```

## API Endpoints

### Health Check
- **GET** `/` - Health check endpoint
- **Response**: Application status and version information

### User Management
- **GET** `/users` - Get all users
- **GET** `/user/<id>` - Get specific user by ID
- **POST** `/users` - Create new user
- **PUT** `/user/<id>` - Update user information
- **DELETE** `/user/<id>` - Delete user

### Search
- **GET** `/search?name=<name>` - Search users by name

### Authentication
- **POST** `/login` - User login

## API Usage Examples

### Create a User
```bash
curl -X POST http://localhost:5000/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "securepass123"
  }'
```

### Get All Users
```bash
curl http://localhost:5000/users
```

### Get User by ID
```bash
curl http://localhost:5000/user/1
```

### Update User
```bash
curl -X PUT http://localhost:5000/user/1 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Smith",
    "email": "johnsmith@example.com"
  }'
```

### Search Users
```bash
curl "http://localhost:5000/search?name=John"
```

### Login
```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "securepass123"
  }'
```

## Response Format

### Success Response
```json
{
  "error": false,
  "message": "Success message",
  "data": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  }
}
```

### Error Response
```json
{
  "error": true,
  "message": "Error description",
  "status_code": 400
}
```

## Testing

### Run Tests
```bash
python -m pytest test_app.py -v
```

### Test Coverage
The test suite covers:
- All API endpoints
- Input validation
- Error handling
- Authentication
- Database operations
- Security features

## Security Features

### Password Security
- **bcrypt hashing**: All passwords are hashed using bcrypt
- **Salt rounds**: Configurable salt rounds (default: 12)
- **Password validation**: Minimum 8 characters, must contain letters and numbers

### Input Validation
- **Email validation**: Proper email format validation
- **Name validation**: Character limits and pattern validation
- **Input sanitization**: Basic sanitization of dangerous characters

### SQL Injection Prevention
- **Parameterized queries**: All database queries use parameterized statements
- **Input sanitization**: Additional sanitization layer

## Database Schema

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Error Handling

The application includes comprehensive error handling:

- **400 Bad Request**: Invalid input data
- **401 Unauthorized**: Invalid credentials
- **404 Not Found**: Resource not found
- **405 Method Not Allowed**: Invalid HTTP method
- **409 Conflict**: Resource conflict (e.g., duplicate email)
- **500 Internal Server Error**: Server-side errors

## Logging

The application uses structured logging with:
- **Info level**: Important operations (user creation, updates, etc.)
- **Error level**: Error conditions and exceptions
- **Timestamps**: All log entries include timestamps

## Migration from Original

### Breaking Changes
1. **Password storage**: Passwords are now hashed (existing plain text passwords won't work)
2. **Response format**: All responses are now JSON with consistent structure
3. **Error handling**: Proper HTTP status codes instead of plain text errors
4. **Input validation**: Stricter validation requirements

### Migration Steps
1. **Backup existing data**: Export existing user data
2. **Update database**: Run `init_db.py` to create new schema
3. **Recreate users**: Users need to be recreated with proper password hashing
4. **Update client code**: Update any client code to handle new response format

## Performance Considerations

- **Database connections**: Proper connection management with context managers
- **Password hashing**: bcrypt is intentionally slow for security (configurable rounds)
- **Input validation**: Efficient validation using regex and libraries
- **Memory usage**: Minimal memory footprint with proper resource cleanup

## Production Deployment

### Security Checklist
- [ ] Change default `SECRET_KEY`
- [ ] Set `DEBUG=False`
- [ ] Use HTTPS in production
- [ ] Configure proper logging
- [ ] Set up monitoring
- [ ] Use production database (PostgreSQL, MySQL)

### Environment Variables
```env
SECRET_KEY=your-production-secret-key
DEBUG=False
HOST=0.0.0.0
PORT=5000
DATABASE_PATH=/path/to/production/database.db
```

## Support

For questions or issues:
1. Check the `CHANGES.md` file for detailed documentation
2. Review the test suite for usage examples
3. Check the logs for error details

## License

This is a refactored version of the original assignment codebase. All improvements and modifications are documented in `CHANGES.md`. 