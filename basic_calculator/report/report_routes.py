"""
report/report_routes.py
-----------------------
Flask Blueprint for the /report endpoint.
Register this blueprint in app.py with:

    from report import report_blueprint
    app.register_blueprint(report_blueprint)
"""

from flask import Blueprint, jsonify
from . import report_db

report_blueprint = Blueprint('report', __name__)


@report_blueprint.route('/report', methods=['GET'])
def report():
    """GET /report
    Returns:
        JSON with:
          - counts: how many times each operation was performed
          - rows:   full calculation history from the DB table (newest first)
    """
    try:
        counts = report_db.get_operation_counts()
        rows   = report_db.get_all_calculations()
        return jsonify({
            'success': True,
            'counts': {
                'addition':       counts.get('+', 0),
                'subtraction':    counts.get('-', 0),
                'multiplication': counts.get('*', 0),
                'division':       counts.get('/', 0),
            },
            'rows': rows
        })
    except Exception as e:
        return jsonify({'error': f'Could not fetch report: {str(e)}'}), 500
