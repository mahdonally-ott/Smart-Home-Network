import os
import logging
from flask import Flask, request, Response, jsonify
import requests
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def send_email():
    sender_email = ""
    app_password = ""
    receiver_email = ""

    subject = "Automatic Email ALERT"
    body = "This is an automatic email sent from the ANSIBLE. \n THE TEMPERATURE HAS DROPPED BELOW FREEZING!"

    # Build message
    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    # Send email through Gmail SMTP
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, app_password)
        server.send_message(msg)

    print("Email sent!")

# ensure logs directory exists (container-side)
os.makedirs("/app/logs", exist_ok=True)
logging.basicConfig(
    filename="/app/logs/gateway.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("gateway")

app = Flask(__name__)

# Map service keys to internal container URLs
BACKENDS = {
    "weather": "http://weather-service:5001",
    "lighting": "http://lighting-service:5002",
}

# List of currently active alerts in the system
alerts = []

@app.route("/")
def check_connection():
    return "Connected to ANSIBLE Successfully."


@app.route("/health")
def health():
    return {"status": "gateway healthy"}


# Simple ping to check the system is online
# To Do: Use this to gather latency data
@app.route("/ping")
def ping():
    return {"msg": "Gateway Online"}


# Get all the alerts that are present in the system
@app.route("/get-all-alerts")
def get_all_alerts():
    return alerts


# Adds an alert to the system if correctly formatted
@app.route("/add-alert", methods=["POST"])
def add_alert():
    json_data = request.get_json()

    new_alert = {
        "level"  : json_data["level"],
        "system" : json_data["system"],
        "message" : json_data["message"]
    }

    alerts.append(new_alert)
    
    if new_alert["level"] == "WARNING":
        send_email()
    
    return jsonify({"status": "ok"}), 200

# Method to purge all the alerts from the ANSIBLE server
@app.route("/purge_alerts")
def purge_alerts():
    alerts = []
    return jsonify({"status": "ok"}), 200



# Get a list of alerts present in the system filtered by their level
@app.route("/get-alerts-by-level", methods=["POST"])
def get_alerts_by_level():
    json_data = request.get_json()

    filter_level = json_data["level"]

    return [entry for entry in alerts if entry.get("level") == filter_level]


# Gateway Routing Logic for the other microservices
@app.route('/<service>/<path:path>', methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
def proxy(service, path):
    logger.info(f"Incoming:[service= {service},  path= {path}, method= {request.method}]")

    if service not in BACKENDS:
        logger.warning(f"Unknown service requested: {service}")
        return {"error": "service not found"}, 404

    backend_base = BACKENDS[service]
    backend_url = f"{backend_base}/{service}/{path}"

    try:
        # Forward the request to the backend
        resp = requests.request(
            method=request.method,
            url=backend_url,
            headers={k: v for k, v in request.headers if k.lower() != 'host'},
            params=request.args,
            data=request.get_data(),
            cookies=request.cookies,
            allow_redirects=False,
            timeout=20
        )

        logger.info(f"Proxied to {backend_url} -> status {resp.status_code}")

        # Build a Flask Response copying status, headers, and content
        excluded_headers = [
            'content-encoding', 'content-length', 'transfer-encoding', 'connection'
        ]
        headers = [(name, value) for (name, value) in resp.raw.headers.items() if name.lower() not in excluded_headers]

        return Response(resp.content, resp.status_code, headers)


    except requests.exceptions.RequestException as e:
        logger.error(f"Error proxying to backend {backend_url}: {e}")
        return {"error": "backend unreachable"}, 502

# Main Run Loop
if __name__ == '__main__':
    logger.info("Starting Gateway on 0.0.0.0:8080")
    app.run(host="0.0.0.0", port=8080, debug=True)