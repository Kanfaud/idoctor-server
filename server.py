"""
iDoctor Central Server - Flask Version
======================================
Receives boot logs from remote iDoctor instances, scans them using local patterns,
and saves the reports centrally.
"""

import os
import json
import logging
from datetime import datetime
from flask import Flask, request, jsonify
from src.core.pattern_detector import PatternDetector

# Initialize App
app = Flask(__name__)
PORT = 5000
API_KEY = "idoctor_secure_sync_2026"  # In production, use environment variables

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Ensure storage directories exist
LOGS_DIR = "received_logs"
REPORTS_DIR = "generated_reports"
for d in [LOGS_DIR, REPORTS_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

# Initialize Pattern Detector
# Note: Ensure diagnostic_patterns.json is in the project root
detector = PatternDetector("diagnostic_patterns.json")

def verify_token():
    """Simple API Key validation"""
    token = request.headers.get("X-API-KEY")
    return token == API_KEY

@app.route('/api/ping', methods=['GET'])
def ping():
    return jsonify({"status": "online", "message": "iDoctor Server is active"}), 200

@app.route('/')
def index():
    """Simple Web Dashboard"""
    reports = os.listdir(REPORTS_DIR)
    logs = os.listdir(LOGS_DIR)
    
    html = """
    <html>
    <head><title>iDoctor Central Server</title>
    <style>
        body { font-family: sans-serif; margin: 40px; background: #f4f7f6; }
        .container { max-width: 800px; margin: auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }
        h2 { color: #34495e; margin-top: 30px; }
        ul { list-style: none; padding: 0; }
        li { padding: 10px; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; }
        a { text-decoration: none; color: #3498db; font-weight: bold; }
        a:hover { color: #2980b9; }
        .tag { font-size: 0.8em; padding: 3px 8px; border-radius: 4px; background: #e0e0e0; }
    </style>
    </head>
    <body>
    <div class="container">
        <h1>iDoctor Central Server</h1>
        <p>Status: <span style="color: green;">● Online</span></p>
        
        <h2>📊 Latest Reports</h2>
        <ul>
    """
    for r in sorted(reports, reverse=True):
        html += f'<li><a href="/reports/{r}">{r}</a> <span class="tag">JSON Report</span></li>'
    
    html += """
        </ul>
        <h2>📂 Synced Logs</h2>
        <ul>
    """
    for l in sorted(logs, reverse=True):
        html += f'<li><a href="/logs/{l}">{l}</a> <span class="tag">Text Log</span></li>'
        
    html += """
        </ul>
    </div>
    </body>
    </html>
    """
    return html

@app.route('/reports/<path:filename>')
def serve_report(filename):
    from flask import send_from_directory
    return send_from_directory(REPORTS_DIR, filename)

@app.route('/logs/<path:filename>')
def serve_log(filename):
    from flask import send_from_directory
    return send_from_directory(LOGS_DIR, filename)

@app.route('/api/sync', methods=['POST'])
def sync_log():
    if not verify_token():
        return jsonify({"error": "Unauthorized"}), 401
    
    data = request.json
    if not data or 'log_content' not in data:
        return jsonify({"error": "No log content provided"}), 400
    
    log_content = data.get('log_content')
    device_id = data.get('device_id', 'unknown_device')
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{device_id}_{timestamp}.txt"
    
    # Save original log
    log_path = os.path.join(LOGS_DIR, filename)
    with open(log_path, 'w', encoding='utf-8') as f:
        f.write(log_content)
    
    # Scan log
    lines = log_content.splitlines()
    detector.analyze_log(lines)
    issues = [
        {
            "id": issue.pattern.id,
            "name": issue.pattern.name,
            "severity": issue.pattern.severity,
            "component": issue.pattern.component,
            "line_num": issue.line_num,
            "diagnosis": issue.pattern.diagnosis
        } for issue in detector.detected_issues
    ]
    
    summary = detector.get_issue_summary()
    
    # Save report
    report_filename = f"report_{filename}.json"
    report_path = os.path.join(REPORTS_DIR, report_filename)
    report_data = {
        "device_id": device_id,
        "timestamp": timestamp,
        "issues": issues,
        "summary": summary
    }
    
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, indent=4)
    
    logger.info(f"Log received and scanned: {filename}")
    
    return jsonify({
        "status": "success",
        "message": "Log processed successfully",
        "report": report_data
    }), 200

if __name__ == '__main__':
    print(f"iDoctor Server starting on port {PORT}...")
    app.run(host='0.0.0.0', port=PORT, debug=True)
