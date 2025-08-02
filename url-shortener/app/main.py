from flask import Flask, jsonify, request, redirect, url_for
from .models import URLShortener
from .utils import validate_url, generate_unique_short_code, normalize_url

app = Flask(__name__)

# Initialize the URL shortener service
url_shortener = URLShortener()

@app.route('/')
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "URL Shortener API"
    })

@app.route('/api/health')
def api_health():
    return jsonify({
        "status": "ok",
        "message": "URL Shortener API is running"
    })

@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    """
    Shorten a URL endpoint
    
    Expected JSON payload:
    {
        "url": "https://www.example.com/very/long/url"
    }
    
    Returns:
    {
        "short_code": "abc123",
        "short_url": "http://localhost:5000/abc123"
    }
    """
    try:
        # Get JSON data
        data = request.get_json()
        if not data or 'url' not in data:
            return jsonify({
                'error': 'Missing URL in request body'
            }), 400
        
        original_url = data['url'].strip()
        
        # Validate URL
        if not validate_url(original_url):
            return jsonify({
                'error': 'Invalid URL format'
            }), 400
        
        # Normalize URL
        normalized_url = normalize_url(original_url)
        
        # Check if URL already exists
        existing_short_code = url_shortener.url_exists(normalized_url)
        if existing_short_code:
            short_url = request.host_url.rstrip('/') + '/' + existing_short_code
            return jsonify({
                'short_code': existing_short_code,
                'short_url': short_url,
                'message': 'URL already shortened'
            }), 200
        
        # Generate unique short code
        short_code = generate_unique_short_code(url_shortener)
        if not short_code:
            return jsonify({
                'error': 'Unable to generate unique short code'
            }), 500
        
        # Create the mapping
        success = url_shortener.create_short_url(normalized_url, short_code)
        if not success:
            return jsonify({
                'error': 'Failed to create URL mapping'
            }), 500
        
        # Return the short URL
        short_url = request.host_url.rstrip('/') + '/' + short_code
        return jsonify({
            'short_code': short_code,
            'short_url': short_url
        }), 201
        
    except Exception as e:
        return jsonify({
            'error': 'Internal server error'
        }), 500

@app.route('/<short_code>')
def redirect_to_original(short_code):
    """
    Redirect to original URL endpoint
    
    Args:
        short_code: The short code to redirect
    
    Returns:
        Redirect to original URL or 404 if not found
    """
    # Validate short code format
    if not short_code or len(short_code) != 6 or not short_code.isalnum():
        return jsonify({
            'error': 'Invalid short code format'
        }), 404
    
    # Get original URL
    original_url = url_shortener.get_original_url(short_code)
    if not original_url:
        return jsonify({
            'error': 'Short code not found'
        }), 404
    
    # Redirect to original URL
    return redirect(original_url, code=302)

@app.route('/api/stats/<short_code>')
def get_stats(short_code):
    """
    Get analytics for a short code
    
    Args:
        short_code: The short code to get stats for
    
    Returns:
    {
        "url": "https://www.example.com/very/long/url",
        "clicks": 5,
        "created_at": "2024-01-01T10:00:00"
    }
    """
    # Validate short code format
    if not short_code or len(short_code) != 6 or not short_code.isalnum():
        return jsonify({
            'error': 'Invalid short code format'
        }), 400
    
    # Get stats
    stats = url_shortener.get_stats(short_code)
    if not stats:
        return jsonify({
            'error': 'Short code not found'
        }), 404
    
    return jsonify(stats), 200

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Endpoint not found'
    }), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        'error': 'Method not allowed'
    }), 405

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'error': 'Internal server error'
    }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)