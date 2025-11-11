#!/usr/bin/env python3
"""
Production entry point for the Canteen Management System
"""
import os
from app import create_app

# Get configuration from environment variable or default to development
config_name = os.getenv('FLASK_ENV', 'development')
app = create_app(config_name)

if __name__ == '__main__':
    # Run the application
    debug_mode = config_name == 'development'
    app.run(debug=debug_mode, host='0.0.0.0', port=int(os.getenv('PORT', 5000)))