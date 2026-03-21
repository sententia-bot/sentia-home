"""Lab Controller — backend proxy for WOL service + node ping status."""

import os
import subprocess
from flask import Flask, jsonify, send_file
import requests

app = Flask(__name__)

WOL_BASE = os.environ.get("WOL_URL", "http://wol.default.svc.cluster.local")

NODES = [
    {"name": "caladan", "ip": "192.168.1.97"},
    {"name": "sietch-tabr", "ip": "192.168.1.102"},
]


def check_alive(ip: str) -> bool:
    """Ping check — 1 packet, 2s timeout."""
    try:
        result = subprocess.run(
            ["ping", "-c", "1", "-W", "2", ip],
            capture_output=True, timeout=5,
        )
        return result.returncode == 0
    except Exception:
        return False


@app.route("/")
def index():
    return send_file("static/index.html")


@app.route("/api/nodes")
def nodes():
    result = []
    for node in NODES:
        alive = check_alive(node["ip"])
        result.append({
            "name": node["name"],
            "ip": node["ip"],
            "status": "Online" if alive else "Offline",
        })
    return jsonify(result)


@app.route("/api/wake/<machine>", methods=["POST"])
def wake(machine):
    try:
        r = requests.post(f"{WOL_BASE}/wake/{machine}", timeout=10)
        return jsonify({"ok": True, "upstream": r.status_code, "body": r.text}), r.status_code
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 502


@app.route("/api/sleep/<machine>", methods=["POST"])
def sleep(machine):
    try:
        r = requests.post(f"{WOL_BASE}/sleep/{machine}", timeout=10)
        return jsonify({"ok": True, "upstream": r.status_code, "body": r.text}), r.status_code
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
