import requests
import time
from haversine import haversine
from math import radians, cos, sin, sqrt, atan2, degrees, asin
from scipy.optimize import minimize

# Your location coordinates
MY_LOCATION = (40.85278, -74.48333)  # Replace with your actual coordinates

# URL to fetch aircraft data from
DATA_URL = "http://192.168.50.147/dump1090/data/aircraft.json"

# Keep track of the last two positions for each aircraft
last_positions = {}

def extend_path(start_point, bearing, extension_distance):
    """ Extend the path in both directions from the start point """
    forward_point = calculate_future_position(start_point, bearing, extension_distance)
    backward_bearing = (bearing + 180) % 360
    backward_point = calculate_future_position(start_point, backward_bearing, extension_distance)
    return backward_point, forward_point

def find_closest_point_on_path(my_location, path_start, path_end):
    """ Find the closest point on the path to my_location """
    num_points = 10  # Increase for more precision
    lat_start, lon_start = path_start
    lat_end, lon_end = path_end
    lat_step = (lat_end - lat_start) / num_points
    lon_step = (lon_end - lon_start) / num_points

    min_distance = None
    for i in range(num_points + 1):
        point_lat = lat_start + i * lat_step
        point_lon = lon_start + i * lon_step
        distance = haversine(my_location, (point_lat, point_lon))
        if min_distance is None or distance < min_distance:
            min_distance = distance
    
    return min_distance


def predict_proximity(hex_code, current_position):
    if hex_code in last_positions and len(last_positions[hex_code]) >= 2:
        previous_position = last_positions[hex_code][-2]
        bearing = calculate_initial_bearing(previous_position, current_position)
        path_start, path_end = extend_path(current_position, bearing, 8.04672)  # 5 miles in km
        return find_closest_point_on_path(MY_LOCATION, path_start, path_end)
    return None


def calculate_distance(lat1, lon1, lat2, lon2):
    return haversine((lat1, lon1), (lat2, lon2))

def calculate_initial_bearing(pointA, pointB):
    lat1, lon1 = map(radians, pointA)
    lat2, lon2 = map(radians, pointB)

    dLon = lon2 - lon1
    x = sin(dLon) * cos(lat2)
    y = cos(lat1) * sin(lat2) - sin(lat1) * cos(lat2) * cos(dLon)
    initial_bearing = atan2(x, y)
    initial_bearing = degrees(initial_bearing)
    compass_bearing = (initial_bearing + 360) % 360

    return compass_bearing

def calculate_future_position(start_point, bearing, distance):
    R = 6371  # Radius of the Earth in km
    d = distance  # Distance in km

    lat1, lon1 = map(radians, start_point)
    bearing = radians(bearing)

    lat2 = asin(sin(lat1) * cos(d/R) + cos(lat1) * sin(d/R) * cos(bearing))
    lon2 = lon1 + atan2(sin(bearing) * sin(d/R) * cos(lat1), cos(d/R) - sin(lat1) * sin(lat2))

    return degrees(lat2), degrees(lon2)


def process_aircraft_data():
    try:
        response = requests.get(DATA_URL)
        data = response.json()
        for aircraft in data['aircraft']:
            if 'lat' in aircraft and 'lon' in aircraft and 'altitude' in aircraft:
                hex_code = aircraft['hex']
                flight_number = aircraft.get('flight', 'N/A').strip()
                current_position = (aircraft['lat'], aircraft['lon'])
                altitude = aircraft['altitude']
                track = aircraft.get('track', 'N/A')
                speed = aircraft.get('speed', 'N/A')  # Speed in knots
                distance_to_aircraft = calculate_distance(MY_LOCATION[0], MY_LOCATION[1], *current_position)
                bearing_to_aircraft = calculate_initial_bearing(MY_LOCATION, current_position)

                if hex_code not in last_positions:
                    last_positions[hex_code] = []
                last_positions[hex_code].append(current_position)
                if len(last_positions[hex_code]) > 2:
                    last_positions[hex_code].pop(0)

                if distance_to_aircraft < 6 and altitude < 7000 and is_aircraft_approaching(hex_code, current_position):  
                    predicted_proximity = predict_proximity(hex_code, current_position)
                    if predicted_proximity is not None and predicted_proximity < 2.414:  # 1.5 miles in km
                        proximity_in_miles = predicted_proximity * 0.621371
                        proximity_in_nm = proximity_in_miles * 1.151
                        time_to_reach = (proximity_in_nm / speed) * 3600  # Time in seconds

                        print(f"Approaching aircraft, {hex_code} - {flight_number}, Altitude: {altitude} ft, "
                              f"Bearing: {bearing_to_aircraft:.2f}°, Distance: {distance_to_aircraft:.2f} miles, "
                              f"Heading: {track}°, Speed: {speed} knots, "
                              f"Predicted proximity: {proximity_in_miles:.2f} miles, "
                              f"Time to closest approach: {time_to_reach:.2f} seconds")
    except requests.RequestException as e:
     print(f"Error fetching data: {e}")

def is_aircraft_approaching(hex_code, current_position):
    if hex_code in last_positions and len(last_positions[hex_code]) >= 2:
        previous_distance = calculate_distance(MY_LOCATION[0], MY_LOCATION[1], *last_positions[hex_code][-2])
        current_distance = calculate_distance(MY_LOCATION[0], MY_LOCATION[1], *current_position)
        return current_distance < previous_distance
    return False

def main():
    print("Monitoring aircraft...")
    while True:
        process_aircraft_data()
        time.sleep(5)

if __name__ == '__main__':
    main()
