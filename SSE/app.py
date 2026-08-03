import os
import json
import queue
import threading
from flask import Flask, request, jsonify, send_from_directory, Response, stream_with_context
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

# ── SSE Client Registry ────────────────────────────────────────────
# Each connected report page gets its own Queue.
# When a calculation is done, we push a message into every queue.
_clients: list[queue.Queue] = []
_clients_lock = threading.Lock()


def _notify_clients(payload: dict):
    """Push a JSON payload to every connected SSE client."""
    data = json.dumps(payload)
    with _clients_lock:
        for q in _clients:
            q.put(data)


# ── Routes ────────────────────────────────────────────────────────

@app.route('/')
def index():
    """Serves the front_end.html file."""
    return send_from_directory(os.path.dirname(__file__), 'front_end.html')

@app.route('/report-page')
def report_page():
    """Serves the live report scorecard page."""
    return send_from_directory(os.path.dirname(__file__), 'report_page.html')

@app.route('/stream')
def stream():
    """
    SSE endpoint — GET /stream
    The report page connects here once and keeps the connection open.
    Whenever a new calculation is saved to the DB, the server pushes
    an event here without the client asking for it.
    """
    def event_generator():
        # Register this client
        q = queue.Queue()
        with _clients_lock:
            _clients.append(q)
        print(f"[SSE] Client connected. Total clients: {len(_clients)}")

        try:
            # Send an initial comment to confirm the connection
            yield ": connected\n\n"

            while True:
                try:
                    # Wait up to 25 s for a new event; if nothing arrives
                    # send a heartbeat comment to keep the connection alive
                    data = q.get(timeout=25)
                    yield f"data: {data}\n\n"
                except queue.Empty:
                    # Heartbeat — keeps proxies / browsers from closing the conn
                    yield ": heartbeat\n\n"

        except GeneratorExit:
            pass
        finally:
            # Unregister this client when they disconnect
            with _clients_lock:
                if q in _clients:
                    _clients.remove(q)
            print(f"[SSE] Client disconnected. Total clients: {len(_clients)}")

    return Response(
        stream_with_context(event_generator()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',   # disable Nginx buffering if behind proxy
            'Connection': 'keep-alive',
        }
    )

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
        'add':      (calculator.add,      '+'),
        'sub':      (calculator.subtract, '-'),
        'multi':    (calculator.multiply, '*'),
        'division': (calculator.divide,   '/')
    }

    if operation not in ops_map:
        return jsonify({'error': f'Unsupported operation: {operation}'}), 400

    calc_func, op_symbol = ops_map[operation]

    try:
        num_a = float(val_a)
        num_b = float(val_b)

        # Execute arithmetic
        result = calc_func(num_a, num_b)

        # Save to DB
        db_manager.insert_calculation(num_a, num_b, op_symbol, result)

        # ── Push SSE event to all connected report pages ───────────
        _notify_clients({
            'value_a':   num_a,
            'value_b':   num_b,
            'operation': operation,   # friendly name: 'add', 'sub', etc.
            'op_symbol': op_symbol,   # actual symbol: '+', '-', etc.
            'result':    result,
            'timestamp': None         # report page will reload from DB for real timestamp
        })
        # ──────────────────────────────────────────────────────────

        return jsonify({
            'success':   True,
            'value_a':   num_a,
            'value_b':   num_b,
            'operation': operation,
            'result':    result
        })

    except ValueError as val_err:
        error_msg = str(val_err)
        try:
            db_manager.insert_calculation(val_a, val_b, op_symbol, None)
        except Exception:
            pass
        return jsonify({'error': error_msg}), 400
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

if __name__ == '__main__':
    host  = os.getenv('FLASK_HOST',  '127.0.0.1')
    port  = int(os.getenv('FLASK_PORT', '5002'))   # ← port 5002 (different from Broadcast)
    debug = os.getenv('FLASK_DEBUG', 'True').lower() in ('true', '1', 't')

    print(f"Starting SSE server on http://{host}:{port} with debug={debug}...")
    # threaded=True is essential — SSE keeps a connection open per client,
    # so Flask must handle multiple connections simultaneously.
    app.run(debug=debug, host=host, port=port, threaded=True)
