import requests
import time
from datetime import datetime
import sqlite3

# URL to fetch aircraft data from
DUMP1090_URL = "http://192.168.50.147/dump1090/data/aircraft.json"

# Mapping of aircraft identifiers to custom flight identifiers
AIRCRAFT_ID_MAPPING = {
    "a81018": "N6189Q",
    "aaf6d1": "N8050J",
    "ad2f7b": "N949KC",
    "a1c361": "N21200"
}

# Database connection
DB_FILE = "adsb_data.db"

def create_table():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pfc_data (
            timestamp TEXT,
            flight TEXT,
            latitude REAL,
            longitude REAL,
            speed INTEGER,
            altitude INTEGER,
            squawk TEXT
        )
    ''')
    conn.commit()
    conn.close()

def insert_data(timestamp, flight, latitude, longitude, speed, altitude, squawk):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO pfc_data (timestamp, flight, latitude, longitude, speed, altitude, squawk)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (timestamp, flight, latitude, longitude, speed, altitude, squawk))
    conn.commit()
    conn.close()

def check_for_aircraft():
    detected_aircraft = []
    try:
        response = requests.get(DUMP1090_URL)
        data = response.json()

        for aircraft in data['aircraft']:
            aircraft_id = aircraft.get('hex')
            if aircraft_id and any(id == aircraft_id for id in AIRCRAFT_ID_MAPPING.keys()):
                print("FOUND A PFC AIRCRAFT!")
                detected_aircraft.append(aircraft)

        return detected_aircraft
    except requests.RequestException as e:
        print(f"Error accessing dump1090 data: {e}")
        return []

def main():
    create_table()  # Ensure the table exists before inserting data
    while True:
        detected_aircraft = check_for_aircraft()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for aircraft in detected_aircraft:
            lat = aircraft.get('lat')
            lon = aircraft.get('lon')
            aircraft_id = aircraft.get('hex')
            if lat is not None and lon is not None:  # Ensure lat and lon are not 'N/A'
                # Use the custom flight identifier if the aircraft ID is in the mapping
                flight_identifier = AIRCRAFT_ID_MAPPING.get(aircraft_id, aircraft_id)
                data = (
                    timestamp,
                    flight_identifier,
                    lat,
                    lon,
                    aircraft.get('speed', 'N/A'),
                    aircraft.get('altitude', 'N/A'),
                    aircraft.get('squawk', 'N/A')
                )
                insert_data(*data)
                print(f"Data written for {data[1]}")

        time.sleep(10)  # Check every 10 seconds

if __name__ == '__main__':
    main()
