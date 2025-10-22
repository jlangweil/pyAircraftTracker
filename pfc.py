import requests
import time
from datetime import datetime
import os

# Pushover API credentials
PUSHOVER_TOKEN = os.getenv('PUSHOVER_TOKEN')
PUSHOVER_USER_KEY = os.getenv('PUSHOVER_USER_KEY')

# URL to fetch aircraft data from
DUMP1090_URL = "http://<raspberry-pi-ip>:8080/data/aircraft.json"

# List of aircraft identifiers (ICAO, Callsign, or Registration)
TARGET_IDENTIFIERS = ["IDENTIFIER1", "IDENTIFIER2", "IDENTIFIER3"]  # Add your target identifiers

def send_pushover_notification(message):
    data = {
        'token': PUSHOVER_TOKEN,
        'user': PUSHOVER_USER_KEY,
        'message': message
    }
    response = requests.post("https://api.pushover.net/1/messages.json", data=data)
    if response.status_code != 200:
        print("Error sending Pushover notification:", response.text)

def check_for_aircraft():
    detected_aircraft = []
    try:
        response = requests.get(DUMP1090_URL)
        data = response.json()

        for aircraft in data['aircraft']:
            aircraft_id = aircraft.get('hex') or aircraft.get('flight')
            if aircraft_id and any(id in aircraft_id for id in TARGET_IDENTIFIERS):
                detected_aircraft.append(aircraft_id)

        return detected_aircraft
    except requests.RequestException as e:
        print(f"Error accessing dump1090 data: {e}")
        return []

def main():
    while True:
        detected_aircraft = check_for_aircraft()
        if detected_aircraft:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            message = f"{timestamp} - Detected aircraft: {', '.join(detected_aircraft)}"
            print(message)
            send_pushover_notification(message)
        else:
            print("No target aircraft detected.")
        time.sleep(60)  # Check every 60 seconds

if __name__ == '__main__':
    main()
