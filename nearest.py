import requests
import math
from haversine import haversine, Unit

# URL to fetch aircraft data from
DATA_URL = "http://192.168.50.147/dump1090/data/aircraft.json"  # Replace with your actual URL
AVIATIONSTACK_API_KEY = "cd21d894ec2397757c3f7554481fd795"
AVIATIONSTACK_BASE_URL = "http://api.aviationstack.com/v1/flights"

# Your location (latitude, longitude)
MY_LOCATION = (40.85278, -74.48333)

def fetch_aircraft_data(url):
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error fetching data: {e}")
        return None

def calculate_bearing(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dLon = lon2 - lon1
    x = math.cos(lat2) * math.sin(dLon)
    y = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dLon)
    bearing = math.atan2(x, y)
    bearing = math.degrees(bearing)
    bearing = (bearing + 360) % 360  # Normalize to 0-360
    return bearing

def find_closest_aircraft(data):
    closest_distance = float('inf')
    closest_aircraft = None

    for aircraft in data.get('aircraft', []):
        if 'lat' in aircraft and 'lon' in aircraft:
            distance = haversine(MY_LOCATION, (aircraft['lat'], aircraft['lon']))
            bearing = calculate_bearing(MY_LOCATION[0], MY_LOCATION[1], aircraft['lat'], aircraft['lon'])
            if distance < closest_distance:
                closest_distance = distance
                aircraft['distance'] = distance
                aircraft['bearing'] = bearing
                closest_aircraft = aircraft

    return closest_aircraft

def format_aircraft_data(aircraft):
    # Basic aircraft data
    callsign = aircraft.get('flight', 'N/A').strip()
    distance = f"{aircraft.get('distance', 0):.2f} miles"
    bearing = f"{aircraft.get('bearing', 0):.2f} degrees"
    speed = f"{aircraft.get('speed', 'N/A')} knots"
    altitude = f"{aircraft.get('altitude', 'N/A')} feet"
    squawk = aircraft.get('squawk', 'N/A')

    # Format the basic details
    formatted_data = (
        f"Callsign: {callsign}\n"
        f"Distance: {distance}\n"
        f"Direction: {bearing}\n"
        f"Speed: {speed}\n"
        f"Altitude: {altitude}\n"
        f"Transponder Code: {squawk}\n"
    )

    # Fetch and add additional flight details if a callsign is available
    if callsign and callsign != "N/A":
        flight_details = fetch_flight_details(callsign)
        if flight_details:
            airline = flight_details.get('airline', {}).get('name', 'N/A')
            departure_airport = flight_details.get('departure', {}).get('airport', 'N/A')
            arrival_airport = flight_details.get('arrival', {}).get('airport', 'N/A')
            formatted_data += (
                f"Airline: {airline}\n"
                f"Departure Airport: {departure_airport}\n"
                f"Arrival Airport: {arrival_airport}\n"
                )
        else:
            formatted_data += "Additional flight information is not available.\n"
    return formatted_data

def fetch_flight_details(callsign):
    params = {
        'access_key': AVIATIONSTACK_API_KEY,
        'flight_icao': callsign
    }
    try:
        response = requests.get(AVIATIONSTACK_BASE_URL, params=params)
        response.raise_for_status()
        flight_data = response.json()
        return flight_data['data'][0] if flight_data['data'] else None
    except requests.RequestException as e:
        print(f"Error fetching flight details: {e}")
        return None

def main():
    data = fetch_aircraft_data(DATA_URL)
    if data:
        closest_aircraft = find_closest_aircraft(data)
        if closest_aircraft:
            formatted_data = format_aircraft_data(closest_aircraft)
            print(formatted_data)
        else:
            print("No aircraft with position data available.")
    else:
        print("Failed to retrieve aircraft data.")

if __name__ == "__main__":
    main()