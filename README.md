# Facility Health Monitor

A small learning project that creates fictional equipment sensor readings and
flags unusual changes for human review.

## What it shows

The app generates seven days of synthetic pressure, temperature, flow, and
vibration readings at ten-minute intervals. It compares each reading with the
previous six hours for that sensor and flags readings more than 3.5 standard
deviations from the recent average.

The dashboard lets a user choose a sensor and view its readings, recent
baseline, and flagged values.

## How to run
## How to run

1. Install Python.
2. Open PowerShell in this project folder.
3. Install the required packages:

   ```powershell
   python -m pip install -r requirements.txt