import os
import logging
from flask import Flask, request, jsonify
from flux_led import WifiLedBulb


# The household bulbs and their IP addresses
bulb_info = {
    "BASEMENT_COMPUTER" : "192.168.2.44",
    "BASEMENT_MAIN" : "192.168.2.45",
    "GARAGE" : "192.168.2.38",
    "BEDROOM_LAMP" : "192.168.2.59",
    "BEDROOM_CLOSET" : "192.168.2.40",
    "KITCHEN_1" : "192.168.2.48",
    "KITCHEN_2" : "192.168.2.46",
    "KITCHEN_3" : "192.168.2.47"
}

rooms = {
    "kitchen" : ["KITCHEN_1","KITCHEN_2","KITCHEN_3"],
    "basement" : ["BASEMENT_COMPUTER", "BASEMENT_MAIN"],
    "bedroom" : ["BEDROOM_LAMP", "BEDROOM_CLOSET"]
}


os.makedirs('/app/logs', exist_ok=True)
logging.basicConfig(
    filename='/app/logs/lighting.log',
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger('lighting')

app = Flask(__name__)


@app.route('/lighting/health')
def health():
    return {"status": "lighting healthy"}

# TO DO:  Get the current staus of all the bulbs in the house
@app.route('/lighting/status')
def status():
    logger.info('lighting.status called')

    status = {}

    for info in bulb_info:
        try: 
            new_bulb = WifiLedBulb(bulb_info[info])
            status[info] = new_bulb.is_on
        except:
            status[info] = "Failed"

    return status
    

# List all available bulbs in the system by name (Dont expose IP here)
@app.route("/lighting/list-all-bulbs")
def list_bulbs():
    return list(bulb_info.keys())

@app.route("/lighting/list-all-rooms")
def list_rooms():
    return list(rooms.keys())

# Method to toggle the ON/OFF status if the given bulb by name
@app.route("/lighting/toggle-bulb", methods=["POST"])
def toggle_bulb():
    json_data = request.get_json()
    requested_bulb = json_data["bulb_name"]
    try:
        bulb = WifiLedBulb(bulb_info[requested_bulb])

        if(bulb.is_on):
            bulb.turnOff()
        else:
            bulb.turnOn()

        return  jsonify({"status": "ok", "toggled": requested_bulb}), 200
    except Exception as e:
        return jsonify({"status": "error", "error": f"could not toggle {requested_bulb}"}), 400
    
# Method to toggle a given room on or off
@app.route("/lighting/toggle-room", methods=["POST"])
def toggle_room():
    json_data = request.get_json()
    requested_room = json_data["room_name"]
    desired_state = json_data["state"]
    try:
       room = rooms[requested_room]

       for bulb in room:
            new_bulb = WifiLedBulb(bulb_info[bulb])

            if(desired_state == "ON"):
               new_bulb.turnOn()
            if(desired_state == "OFF"):
                new_bulb.turnOff()
           


       return  jsonify({"status": "ok", "toggled": requested_room}), 200
    except Exception as e:
       return jsonify({"status": "error", "error": f"could not toggle {requested_room}"}), 400

# Main run loop
if __name__ == '__main__':
    logger.info('Starting Lighting-Service on 0.0.0.0:5002')

    app.run(host="0.0.0.0", port=5002, debug=True)
