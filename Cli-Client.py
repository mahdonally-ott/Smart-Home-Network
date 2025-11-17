import requests
import json

# Controls if we are in debug mode or not
DEBUG_MODE = False

# URL of the ANSIBLE Server
BASE_URL = "http://localhost:8080"

def check_ansible_connection():
    r = requests.get(f"{BASE_URL}/")

    if DEBUG_MODE:
        print("Response:", r)

    print(r.text)


# Ping the ANSIBLE
# TO DO: Collect latency data
def ping_ansible():
    r = requests.get(f"{BASE_URL}/ping")

    if DEBUG_MODE:
        print("Response:", r)

    print(r.text)


# Create an alert on the ANSIBLE server
def create_ansible_alert():
    r = requests.get(f"{BASE_URL}/add-alert")

    if DEBUG_MODE:
        print("Response:", r)

    print(r.text)

# Get all ANSIBLE alerts
def get_all_ansible_alerts():
    r = requests.get(f"{BASE_URL}/get-all-alerts")

    if DEBUG_MODE:
        print("Response:", r)

    print(r.text)


def get_all_available_bulbs():
    r = requests.get(f"{BASE_URL}/lighting/list-all-bulbs")

    if DEBUG_MODE:
        print("Response:", r)

    return r.text

def get_all_available_rooms():
    r = requests.get(f"{BASE_URL}/lighting/list-all-rooms")

    if DEBUG_MODE:
        print("Response:", r)

    return r.text


# Send a POST request to the server to toggle a selected bulb
def toggle_bulb(selected_bulb):
    print("Toggling: " + selected_bulb)
    payload = {"bulb_name": selected_bulb}

    r = requests.post(f"{BASE_URL}/lighting/toggle-bulb", json=payload)
    input("Press enter to continue")

def toggle_room(selected_room, state):
    print("Toggling: " + selected_room)
    payload = {"room_name": selected_room, "state": "ON" if state == "1" else "OFF"}

    r = requests.post(f"{BASE_URL}/lighting/toggle-room", json=payload)
    print(r.text)
    input("Press enter to continue")


def get_house_bulb_status():
    r = requests.get(f"{BASE_URL}/lighting/status")

    if DEBUG_MODE:
        print("Response:", r)

    return r.text

def get_current_weather():
    r = requests.get(f"{BASE_URL}/weather/now")

    if DEBUG_MODE:
        print("Response:", r)

    return r.text



def main():

    while True:
        print("\n=== Client Menu ===")
        print("DEBUG MODE: ", DEBUG_MODE)
        print("1. Check connection with ANSIBLE.")
        print("2. Ping ANSIBLE.")
        print("3. Create ANSIBLE Alert.")
        print("4. Print all ANSIBLE alerts.")
        print("5. List all bulbs in House.")
        print("6. Toggle Bulb")
        print("7. List all rooms in House.")
        print("8. Toggle Room")
        print("9. List Status of All Bulbs in House.")
        print("10. Get current Weather at House.")
        print("0. Exit")
        
        choice = input("Choose an option: ").strip()
        print()

        if choice == "1":
            # Test connection with the ANSIBLE server
            check_ansible_connection()
            continue
        if choice == "2":
            # Ping the ANSIBLE
            ping_ansible()
            continue
        if choice == "3":
            # Create an ANSIBLE alert
            # TO DO: Make this a POST request that sends data to be stored on the server
            create_ansible_alert()
            continue
        if choice == "4":
            # Get and print all the ANSIBLE alerts
            get_all_ansible_alerts()
            continue
        if choice == "5":
            print(get_all_available_bulbs())
            input("Press enter to continue")
            continue
        if choice == "6":
            print("AVAILABLE BULBS")
            
            bulbs = json.loads(get_all_available_bulbs())
            num = 0

            for bulb in bulbs:
                print(str(num) + " : " + bulb)
                num = num + 1

            bulb_choice = input("Enter bulb number to toggle:").strip()
            
            
            toggle_bulb(bulbs[int(bulb_choice)])

            continue
        if choice == "7":
            print(get_all_available_rooms())
            input("Press enter to continue")
            continue
        if choice == "8":
            print("AVAILABLE ROOMS")

            rooms = json.loads(get_all_available_rooms())
            num = 0

            for room in rooms:
                print(str(num) + " : " + room)
                num = num + 1

            room_choice = input("Enter room number to toggle:").strip()
            
            state_choice = input("Enter 1 for ON and 0 for OFF").strip()

            toggle_room(rooms[int(room_choice)], state_choice)

            continue
        if choice == "9":
            print(get_house_bulb_status())
            input("Press enter to continue")
            continue
        if choice == "10":
            print(get_current_weather())
            input("Press enter to continue")
            continue
        if choice == "0":
            # Exit the client
            print("Exiting client.")
            break
        else:
            print("Invalid option. Try again.")

if __name__ == "__main__":
    main()
