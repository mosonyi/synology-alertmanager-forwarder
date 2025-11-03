# Synology Chat Forwarder for Prometheus Alertmanager

A lightweight bridge that allows **Prometheus Alertmanager** to send alerts to **Synology Chat**.

Alertmanager’s native Slack/JSON payload is not fully compatible with Synology Chat, which expects a legacy
`payload={"text":"..."}` format.  
This forwarder translates Alertmanager’s webhook JSON into the format Synology Chat understands.

---

## 🧩 Features

- Converts Alertmanager webhook JSON → Synology Chat `payload={"text":"..."}` format  
- Works with any Alertmanager instance (Docker, Swarm, Kubernetes, bare-metal)  
- Lightweight (~30 MB container, Python + Flask)  
- Customizable message formatting  
- Supports both self-signed and trusted HTTPS certificates  
- Simple configuration via environment variables  

---

## 🚀 Quick Start

### 1. Build and Run the Forwarder

Clone or copy the files:

```bash
# Build the image
docker build -t syno-forwarder:local .

# Run the container
docker run -d --name syno-forwarder -p 8080:8080   -e SYNO_URL='https://<your-synology>:5001/webapi/entry.cgi?api=SYNO.Chat.External&method=incoming&version=2&token=%22YOUR_TOKEN%22'   -e VERIFY_TLS=false   --restart unless-stopped   syno-forwarder:local
```

> **Note:**  
> If your NAS uses a valid TLS certificate, set `-e VERIFY_TLS=true`.

---

### 2. Configure Alertmanager

Add a receiver that posts alerts to the forwarder:

```yaml
receivers:
  - name: synology-chat
    webhook_configs:
      - url: 'http://syno-forwarder:8080/alert'
        send_resolved: true
```

Add or modify your routes to send specific severities or alert groups to this receiver:

```yaml
route:
  receiver: 'default'
  routes:
    - match_re:
        severity: critical
      receiver: 'synology-chat'
```

Reload Alertmanager:

```bash
curl -X POST http://localhost:9093/-/reload
```

---

### 3. Verify the Integration

Send a test alert manually:

```bash
curl -X POST http://localhost:9093/api/v2/alerts   -H 'Content-Type: application/json'   -d '[{
        "labels": {"alertname": "TestAlert", "severity": "critical", "instance": "test.local"},
        "annotations": {"summary": "Alertmanager → Synology Chat test"},
        "startsAt": "'"$(date -u +%Y-%m-%dT%H:%M:%SZ)"'"
      }]'
```

You should receive a message in your Synology Chat channel 🎉

---

## 🧠 Environment Variables

| Variable | Description | Default |
|-----------|--------------|----------|
| `SYNO_URL` | Full Synology Chat webhook URL (including `token` parameter) | **required** |
| `VERIFY_TLS` | Set to `true` if your NAS certificate is trusted | `false` |

---

## 🔍 Health Check

The container exposes a simple health endpoint:

```bash
curl http://localhost:8080/healthz
# → ok
```

---

## 🛠️ Development Notes

### Local Testing
You can test the bridge without Alertmanager:

```bash
curl -X POST http://localhost:8080/alert   -H 'Content-Type: application/json'   -d '{
        "status": "firing",
        "commonLabels": {"alertname": "LocalTest"},
        "alerts": [
          {"labels": {"severity": "critical", "instance": "localhost"},
           "annotations": {"summary": "Forwarder test alert"}}
        ]
      }'
```

---

## 📜 License

MIT License © 2025 — freely usable and modifiable.

---

## 💬 Example Output

In Synology Chat you’ll see messages like:

```
*TestAlert* (FIRING)
• Forwarder test alert [critical] test.local
```

---

### 🧩 Credits
Created to simplify integration between **Prometheus Alertmanager** and **Synology Chat**.
