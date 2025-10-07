from app import create_app
import os
import logging

# Enable detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()  # This will output to console
    ]
)

app = create_app()

if __name__ == '__main__':
    # Set Flask logger level
    app.logger.setLevel(logging.DEBUG)
    
    port = int(os.environ.get('PORT', 5000))
    debug = True  # Force debug mode
    
    # Note: Using FLASK_DEBUG instead of deprecated FLASK_ENV
    app.run(host='0.0.0.0', port=port, debug=debug)