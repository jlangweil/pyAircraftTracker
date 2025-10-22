import argparse
import sqlite3
import re
from datetime import datetime

# Parse command-line arguments
parser = argparse.ArgumentParser(description='Import flight data into the database.')
parser.add_argument('filename', help='The filename containing the flight data')
parser.add_argument('flight', help='The flight value to insert with each row')
args = parser.parse_args()

# Regular expression to parse each line
line_regex = re.compile(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}), Lat: ([\d.-]+), Long: ([\d.-]+), Alt: (\d+), Speed: (\d+), Squawk: (\d+)')

def insert_data(cursor, timestamp, flight, latitude, longitude, altitude, speed, squawk):
    # Check for existing data
    cursor.execute('SELECT * FROM pfc_data WHERE flight=? AND timestamp=?', (flight, timestamp))
    if cursor.fetchone() is None:
        cursor.execute('INSERT INTO pfc_data (timestamp, flight, latitude, longitude, speed, altitude, squawk) VALUES (?, ?, ?, ?, ?, ?, ?)',
                       (timestamp, flight, latitude, longitude, speed, altitude, squawk))

def main():
    # Connect to the SQLite database
    conn = sqlite3.connect('adsb_data.db')
    cursor = conn.cursor()

    # Read the file and insert data
    with open(args.filename, 'r') as file:
        for line in file:
            match = line_regex.match(line.strip())
            if match:
                timestamp_str, lat, long, alt, speed, squawk = match.groups()
                # Convert timestamp to a format that SQLite understands
                timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S').isoformat()
                insert_data(cursor, timestamp, args.flight, lat, long, alt, speed, squawk)

    # Commit changes and close the database connection
    conn.commit()
    conn.close()

if __name__ == '__main__':
    main()
