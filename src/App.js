import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Polyline, Popup, Tooltip } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import { differenceInMinutes, parseISO, isToday } from 'date-fns';

const MapComponent = () => {
  const [segments, setSegments] = useState([]);
  const [showTodayOnly, setShowTodayOnly] = useState(false);

  useEffect(() => {
    fetch('http://192.168.50.136:3001/api/aircraft')
      .then(response => response.json())
      .then(data => {
        const processedSegments = processSegments(data.data);
        setSegments(processedSegments);
      });
  }, [showTodayOnly]); // Re-fetch when showTodayOnly changes

  const processSegments = (data) => {
    const flightData = {};
    const segmentColors = {};
    const colors = ["red", "blue", "green", "purple", "orange", "yellow"];
    let colorIndex = 0;

    data.forEach(point => {
      const { flight, timestamp } = point;
      if (!flightData[flight]) {
        flightData[flight] = [];
        segmentColors[flight] = colors[colorIndex++ % colors.length];
      }
      flightData[flight].push(point);
    });

    Object.keys(flightData).forEach(flight => {
      flightData[flight].sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));
    });

    const newSegments = [];
    Object.keys(flightData).forEach(flight => {
      let currentSegment = [];
      flightData[flight].forEach((point, index, array) => {
        if (showTodayOnly && !isToday(new Date(point.timestamp))) {
          return; // Skip points not from today if filter is active
        }
        const segmentPoint = { ...point, position: [point.latitude, point.longitude] };
        currentSegment.push(segmentPoint);
        if (index < array.length - 1) {
          const currentTime = parseISO(point.timestamp);
          const nextTime = parseISO(array[index + 1].timestamp);
          if (differenceInMinutes(nextTime, currentTime) > 10) {
            newSegments.push({ points: currentSegment, color: segmentColors[flight], flight: flight });
            currentSegment = [];
          }
        } else {
          newSegments.push({ points: currentSegment, color: segmentColors[flight], flight: flight });
        }
      });
    });

    return newSegments;
  };

  return (
    <>
      <button onClick={() => setShowTodayOnly(!showTodayOnly)}>
        {showTodayOnly ? 'Show All Flights' : 'Show Today\'s Flights'}
      </button>
      <MapContainer center={[40.8752247, -74.2813503]} zoom={10} style={{ height: '800px', width: '100%' }}>
        <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
        {segments.map((segment, idx) => (
          <Polyline key={idx} positions={segment.points.map(point => point.position)} color={segment.color}>
            <Popup>
              Flight: {segment.flight}<br />
              Pressure Altitude: {segment.points[0].altitude}<br />
              Speed: {segment.points[0].speed}
            </Popup>
          </Polyline>
        ))}
      </MapContainer>
    </>
  );
};

export default MapComponent;
