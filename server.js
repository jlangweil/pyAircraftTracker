const express = require('express');
const sqlite3 = require('sqlite3').verbose();
const cors = require('cors'); // Import CORS module
const app = express();
const PORT = 3001;

// Use CORS middleware to allow all origins
app.use(cors());

// Open the SQLite database
const db = new sqlite3.Database('../adsb_data.db', sqlite3.OPEN_READONLY, (err) => {
  if (err) {
    console.error('Error opening database', err);
  } else {
    console.log('Connected to the SQLite database.');
  }
});

app.get('/api/aircraft', (req, res) => {
  db.all('SELECT * FROM pfc_data order by flight, timestamp desc', [], (err, rows) => {
    if (err) {
      res.status(400).json({ "error": err.message });
      return;
    }
    res.json({
      "message": "success",
      "data": rows
    });
  });
});

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
