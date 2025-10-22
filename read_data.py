import sqlite3
import json

def query_data():
    conn = sqlite3.connect('adsb_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT timestamp, latitude, longitude, flight FROM aircraft_data where latitude is not null ORDER BY timestamp")
    rows = cursor.fetchall()
    conn.close()
    return rows

def main():
    data = query_data()
    with open('aircraft_data.json', 'w') as f:
        json.dump(data, f)

if __name__ == '__main__':
    main()
