from flask import Flask, request, jsonify
import os, requests, json

app = Flask(__name__)

SYNO_URL = os.environ["SYNO_URL"]  # full Synology webhook URL (exactly as given by DSM)
VERIFY_TLS = os.environ.get("VERIFY_TLS", "false").lower() == "true"  # set true if your NAS cert is trusted

def render_text(am):
    # am is the Alertmanager webhook JSON (dict)
    status = am.get("status", "")
    cl = am.get("commonLabels", {})
    title = cl.get("alertname", "Alert")
    lines = [f"*{title}* ({status.upper()})"]

    for a in am.get("alerts", []):
        lbl = a.get("labels", {})
        ann = a.get("annotations", {})
        inst = lbl.get("instance", "")
        sev = lbl.get("severity", "")
        summ = ann.get("summary") or ann.get("message") or ""
        if inst or sev or summ:
            lines.append(f"• {summ} [{sev}] {inst}")
    return "\n".join(lines)

@app.route("/alert", methods=["POST"])
def alert():
    data = request.get_json(force=True, silent=True) or {}
    text = render_text(data)
    # Synology “legacy” form-encoded payload
    r = requests.post(
        SYNO_URL,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data={"payload": json.dumps({"text": text})},
        timeout=10,
        verify=VERIFY_TLS
    )
    return jsonify({"synology_status": r.status_code, "synology_body": r.text}), r.status_code

@app.route("/healthz")
def healthz():
    return "ok\n", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
