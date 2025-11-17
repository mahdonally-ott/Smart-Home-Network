import os
import logging
from flask import Flask
import time
import threading
import requests
from datetime import datetime


os.makedirs('/app/logs', exist_ok=True)

logging.basicConfig(
    filename='/app/logs/weather.log',
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)

logger = logging.getLogger('weather')

app = Flask(__name__)

@app.route('/weather/health')
def health():
    return {"status": "weather healthy"}

@app.route('/weather/now')
def now():
    logger.info('weather.now called')

    # placeholder static data; replace with real API calls as needed
    return check_weather()

# Function to preform weather check
def check_weather():
    logger.info("check_weather triggered")

    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=45.282&longitude=-75.72&hourly=temperature_2m"
    )

    r = requests.get(url, timeout=10)
    data = r.json()

    # Extract latest temperature
    hours = data["hourly"]["time"]
    temps = data["hourly"]["temperature_2m"]

    # Find the temperature closest to "now"
    now_iso = datetime.utcnow().strftime("%Y-%m-%dT%H:00")
    if now_iso in hours:
        idx = hours.index(now_iso)
        temp_now = temps[idx]
    else:
        # fallback: last entry
        temp_now = temps[-1]


    # If the temperature is below freezing it sends an alert to the ANSIBLE
    if(int(temp_now) < 0):
        print("Messaging Ansible")
        payload = {"level": "WARNING", "system" : "Weather-Service", "message" : "Temp has dropped below freezing."}

        send_alert(payload)


    return str(temp_now)

# Function to send the alert with a certain number of retries in case the ANSIBLE isnt up and running yet
def send_alert(payload, retries=5, delay=5):
    for attempt in range(retries):
        try:
            r = requests.post("http://ansible-server:8080/add-alert", json=payload, timeout=5)
            return r
        except requests.exceptions.RequestException as e:
            logger.error(f"Alert send failed (attempt {attempt+1}/{retries}): {e}")
            time.sleep(delay)
    logger.error("Failed to send alert after retries.")


# Function runs continuously in the background and send alerts to the ANSIBLE when necessary
def weather_loop(): 
    while True:
        check_weather()
        time.sleep(3600)   # 1 hour

if __name__ == '__main__':
    logger.info('Starting Weather-Service on 0.0.0.0:5001')
    threading.Thread(target=weather_loop, daemon=True).start()
    app.run(host="0.0.0.0", port=5001, debug=True)
