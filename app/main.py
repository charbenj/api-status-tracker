import time
from flask import Flask, jsonify, render_template_string
import requests

app = Flask(__name__)

TARGETS = [
    {"name": "Google Cloud Status (GCP)", "url": "https://status.cloud.google.com/"},
    {"name": "Core API Check (Example)", "url": "https://httpbin.org/status/200"},
]

DASHBOARD_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>API Service Status Tracker</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 720px; margin: 40px auto; padding: 0 20px; background: #0f172a; color: #f8fafc; }
    h1 { font-size: 1.5rem; }
    .card { display: flex; justify-content: space-between; align-items: center; background: #1e293b; padding: 14px 18px; border-radius: 8px; margin-bottom: 10px; }
    .up { color: #4ade80; font-weight: 600; }
    .down { color: #f87171; font-weight: 600; }
    .meta { color: #94a3b8; font-size: 0.85rem; }
  </style>
</head>
<body>
  <h1>API Service Status Tracker</h1>
  <p class="meta">Cross-cloud synthetic health checks (AWS &rarr; GCP)</p>
  {% for item in results %}
    <div class="card">
      <div>
        <div>{{ item.name }}</div>
        <div class="meta">{{ item.url }} &bull; {{ item.latency_ms }} ms</div>
      </div>
      <div class="{{ 'up' if item.up else 'down' }}">
        {{ 'UP (' ~ item.status_code ~ ')' if item.up else 'DOWN' }}
      </div>
    </div>
  {% endfor %}
</body>
</html>
"""


def check_endpoint(target: dict) -> dict:
    start = time.perf_counter()
    try:
        response = requests.get(target["url"], timeout=3)
        latency_ms = round((time.perf_counter() - start) * 1000, 1)
        return {
            "name": target["name"],
            "url": target["url"],
            "up": 200 <= response.status_code < 400,
            "status_code": response.status_code,
            "latency_ms": latency_ms,
        }
    except requests.RequestException:
        latency_ms = round((time.perf_counter() - start) * 1000, 1)
        return {
            "name": target["name"],
            "url": target["url"],
            "up": False,
            "status_code": None,
            "latency_ms": latency_ms,
        }


@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/api/status")
def api_status():
    results = [check_endpoint(t) for t in TARGETS]
    return jsonify({"services": results}), 200


@app.route("/")
def dashboard():
    results = [check_endpoint(t) for t in TARGETS]
    return render_template_string(DASHBOARD_HTML, results=results)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)