# Aircraft Tracking System

A real-time aircraft tracking application that monitors and visualizes flight data using ADS-B (Automatic Dependent Surveillance-Broadcast) technology. This system collects flight data from local receivers, stores it in a database, and provides a web-based interface for visualization.

## Features

- **Real-time Aircraft Detection**: Monitors specific aircraft based on their ICAO hex codes
- **Flight Path Visualization**: Interactive map showing flight paths with different colors for each aircraft
- **Data Persistence**: Stores flight data in SQLite database for historical analysis
- **Proximity Alerts**: Calculates and alerts when aircraft are approaching your location
- **Flight Information Lookup**: Integrates with aviation APIs to get detailed flight information
- **Web Interface**: React-based frontend with real-time updates

## Project Structure

```
.
├── src/                    # React frontend source
│   ├── App.js             # Main React component with map visualization
│   └── ...
├── public/                 # Public assets and flight data
│   └── ad2f7b.txt         # Sample flight tracking data
├── server.js              # Express API server
├── pfc-tracker.py         # Main tracking script
├── prox.py                # Proximity detection script
├── nearest.py             # Find nearest aircraft
├── importflights.py       # Import flight data from files
├── flight.py              # Aviation API integration
├── read_data.py           # Database query utilities
└── adsb_data.db          # SQLite database (created on first run)
```

## Prerequisites

- Node.js and npm
- Python 3.x
- Access to a dump1090 ADS-B receiver (or similar)
- Aviation Stack API key (for flight details)

## Installation

1. Clone the repository:
```bash
git clone [repository-url]
cd [repository-name]
```

2. Install Node.js dependencies:
```bash
npm install
```

3. Install Python dependencies:
```bash
pip install requests haversine scipy sqlite3 argparse
```

4. Configure your settings:
   - Update `DUMP1090_URL` in Python scripts with your receiver's address
   - Add your Aviation Stack API key to `AVIATIONSTACK_API_KEY`
   - Set your location coordinates in `MY_LOCATION`

## Configuration

### Aircraft Monitoring
Edit the `AIRCRAFT_ID_MAPPING` in `pfc-tracker.py` to track specific aircraft:

```python
AIRCRAFT_ID_MAPPING = {
    "a81018": "N6189Q",
    "aaf6d1": "N8050J",
    "ad2f7b": "N949KC",
    "a1c361": "N21200"
}
```

### Location Settings
Update your coordinates in the Python scripts:
```python
MY_LOCATION = (40.85278, -74.48333)  # Your latitude, longitude
```

## Usage

### Start the Backend Server
```bash
node server.js
```
The API server will run on port 3001.

### Run the Aircraft Tracker
```bash
python pfc-tracker.py
```
This will continuously monitor for specified aircraft and log their positions.

### Start the React Frontend
```bash
npm start
```
The web interface will be available at http://localhost:3000

### Additional Tools

**Find Nearest Aircraft:**
```bash
python nearest.py
```

**Check Proximity Alerts:**
```bash
python prox.py
```

**Import Historical Flight Data:**
```bash
python importflights.py [filename] [flight-id]
```

## API Endpoints

- `GET /api/aircraft` - Returns all tracked aircraft data

## Database Schema

The SQLite database uses the following schema:

```sql
CREATE TABLE pfc_data (
    timestamp TEXT,
    flight TEXT,
    latitude REAL,
    longitude REAL,
    speed INTEGER,
    altitude INTEGER,
    squawk TEXT
);
```

## Features in Detail

### Real-time Tracking
The system polls the dump1090 receiver every 10 seconds for aircraft data and stores positions for monitored aircraft.

### Map Visualization
- Interactive Leaflet map centered on your location
- Color-coded flight paths for different aircraft
- Toggle between showing all flights or today's flights only
- Click on paths to see flight details

### Proximity Detection
- Monitors aircraft within 6 miles and below 7000 feet
- Predicts closest approach distance and time
- Alerts when aircraft will pass within 1.5 miles

## Environment Variables

For production use, consider setting these as environment variables:
- `PUSHOVER_TOKEN` - For push notifications (optional)
- `PUSHOVER_USER_KEY` - For push notifications (optional)

