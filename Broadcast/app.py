import os
from flask import Flask, request, jsonify, send_from_directory
from dotenv import load_dotenv
import calculator
import db_manager
from report import report_blueprint   # Report feature – separate module

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Ensure the database is initialized when starting the server
if not os.path.exists(db_manager.DB_PATH):
    print("Database not found. Initializing...")
    db_manager.init_db()

# Register the report blueprint (provides GET /report)
app.register_blueprint(report_blueprint)

@app.route('/')
def index():
    """Serves the front_end.html file."""
    return send_from_directory(os.path.dirname(__file__), 'front_end.html')

@app.route('/report-page')
def report_page():
    """Serves the live report scorecard page."""
    return send_from_directory(os.path.dirname(__file__), 'report_page.html')

@app.route('/calculate', methods=['POST'])
def calculate():
    """Handles calculator API requests, performs calculations, logs to DB, and returns results."""
    data = request.get_json() or {}
    
    val_a = data.get('value_a')
    val_b = data.get('value_b')
    operation = data.get('operation')
    
    if val_a is None or val_b is None or not operation:
        return jsonify({'error': 'Missing required fields (value_a, value_b, operation)'}), 400
    
    # Map friendly operation names to calculator functions
    ops_map = {
        'add': (calculator.add, '+'),
        'sub': (calculator.subtract, '-'),
        'multi': (calculator.multiply, '*'),
        'division': (calculator.divide, '/')
    }
    
    if operation not in ops_map:
        return jsonify({'error': f'Unsupported operation: {operation}'}), 400
    
    calc_func, op_symbol = ops_map[operation]
    
    try:
        # Convert inputs to float
        num_a = float(val_a)
        num_b = float(val_b)
        
        # Execute basic arithmetic operation
        result = calc_func(num_a, num_b)
        
        # Record operation, values, and result in the DB layer
        db_manager.insert_calculation(num_a, num_b, op_symbol, result)
        
        return jsonify({
            'success': True,
            'value_a': num_a,
            'value_b': num_b,
            'operation': operation,
            'result': result
        })
        
    except ValueError as val_err:
        # Catch division by zero or conversion errors
        error_msg = str(val_err)
        # Log the failed calculation with null result if relevant
        try:
            db_manager.insert_calculation(val_a, val_b, op_symbol, None)
        except Exception:
            pass
        return jsonify({'error': error_msg}), 400
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

if __name__ == '__main__':
    host = os.getenv('FLASK_HOST', '127.0.0.1')
    port = int(os.getenv('FLASK_PORT', '5001'))
    debug = os.getenv('FLASK_DEBUG', 'True').lower() in ('true', '1', 't')
    
    print(f"Starting server on http://{host}:{port} with debug={debug}...")
    app.run(debug=debug, host=host, port=port)
