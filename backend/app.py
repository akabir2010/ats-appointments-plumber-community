from flask import Flask, jsonify
from flask_cors import CORS
from database import init_db
from config import Config
from routes import client_bp, admin_bp, health_bp, auth_bp, client_auth_bp

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Enable CORS
CORS(app, resources={r"/api/*": {"origins": Config.CORS_ORIGINS}})

# Register blueprints
app.register_blueprint(client_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(health_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(client_auth_bp)


# ========================================
# ERROR HANDLERS
# ========================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


# ========================================
# MAIN
# ========================================

if __name__ == '__main__':
    # Initialize database tables
    init_db()
    
    # Run the application
    app.run(debug=True, host='0.0.0.0', port=5000)
