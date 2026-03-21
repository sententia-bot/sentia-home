"""Lab Controller — backend proxy for WOL service + K8s node status."""

import os
import json
import subprocess
from flask import Flask, jsonify, send_file, request
import requests

app = Flask(__name__)

WOL_BASE = os.environ.get("WOL_URL", "http://wol.default.svc.cluster.local")

NODES = [
    {"name": "caladan", "ip": "192.168.1.97"},
    {"name": "sietch-tabr", "ip": "192.168.1.102"},
]


def get_node_status(node_name: str) -> str:
    """Query kubectl for node Ready condition."""
    try:
        result = subprocess.run(
            ["kubectl", "get", "node", node_name, "-o",
             "jsonpath={.status.conditions[?(@.type=='Ready')].status}"],
            capture_output=True, text=True, timeout=5,
        )
        return "Ready" if result.stdout.strip() == "True" else "NotReady"
    except Exception:
        return "Unknown"


@app.route("/")
def index():
    return send_file("static/index.html")


@app.route("/api/nodes")
def nodes():
    result = []
    for node in NODES:
        status = get_node_status(node["name"])
        result.append({
            "name": node["name"],
            "ip": node["ip"],
            "status": status,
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
