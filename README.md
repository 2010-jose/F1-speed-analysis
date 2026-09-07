# Formula 1 Session Analyzer

This project uses the [FastF1](https://docs.fastf1.dev/) library to load official Formula 1 session data and generate analysis charts or tables.

The main program is `f1.py`. It allows you to analyze telemetry, lap performance, tire usage, track position evolution, and more.

## Requirements

- Python 3.9 or higher
- Internet connection on the first query for a session
- Data available for the chosen year, GP, and session

## Libraries

The program uses:

- `fastf1`: loads sessions, laps, and Formula 1 telemetry
- `matplotlib`: creates the charts
- `pandas`: organizes, calculates, and displays data

## Installation

Open PowerShell or a terminal in the `Fast F1` folder.

### 1. Check Python

```powershell
python --version
```

If that command does not work on Windows, try:

```powershell
py --version
```

### 2. Create a virtual environment

Recommended to keep this project's libraries separate from other Python installations:

```powershell
python -m venv .venv
```

### 3. Activate the virtual environment

In PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

In Command Prompt:

```cmd
.venv\Scripts\activate
```

If PowerShell blocks activation due to execution policy, run PowerShell normally and use:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Then activate the virtual environment again.

### 4. Upgrade pip

```powershell
python -m pip install --upgrade pip
```

### 5. Install the libraries

```powershell
python -m pip install fastf1 matplotlib pandas
```

## Running the project

With the virtual environment active and inside the `Fast F1` folder, run:

```powershell
python f1.py
```

If the system uses `py`, run:

```powershell
py f1.py
```

The program asks a few questions:

1. GP year
2. GP or circuit name, in English
3. Session to analyze
4. Drivers to compare
5. Type of data to analyze

## Accepted sessions

Use one of the following options when the program asks for the session:

- `FP1`: first free practice
- `FP2`: second free practice
- `FP3`: third free practice
- `Q`: qualifying
- `R`: race
- `SQ`: Sprint Qualifying
- `S`: Sprint

The availability of each session depends on the calendar for the selected year.

## GP or circuit name

Type the name in English. Examples:

```text
Monaco
Silverstone
Monza
Spa-Francorchamps
Suzuka
Bahrain
Sao Paulo
```

You can also use the event name as recognized by FastF1. If the program does not find the session, try the official circuit or GP name.

## Driver selection

After loading the session, the program shows the abbreviations of the available drivers, for example:

```text
VER, HAM, LEC, NOR
```

- Press `Enter` to analyze all drivers.
- To compare only some, enter the abbreviations separated by commas:

```text
VER, LEC, NOR
```

Incorrectly typed drivers are ignored. If no valid drivers are provided, all drivers are analyzed.

## Available data

The menu presents these options:

1. Speed along the circuit
2. Throttle
3. Brake
4. Gear
5. RPM
6. DRS
7. GPS trace
8. Estimated acceleration
9. Lap times
10. Sector times
11. Tyres and stints
12. Pit stops
13. Weather
14. Positions during the session

The telemetry, GPS, and acceleration options use the fastest available lap for each driver.

### Charts

The options below open Matplotlib charts:

- Speed
- Throttle
- Brake
- Gear
- RPM
- DRS
- GPS trace
- Estimated acceleration
- Positions during the session

Close the chart window for the program to finish the analysis.

### Terminal tables

These options display the results directly in the terminal:

- Lap times
- Sector times
- Tyres and stints
- Pit stops
- Weather

## Data cache

On the first run of a session, FastF1 downloads the data and this may take time. The program automatically creates the folder:

```text
Fast F1/f1_cache/
```

Later queries may be faster because the data is already stored locally.

The cache folder can take up a lot of space. It can be removed manually when needed to free up space; the data will be downloaded again on the next query.

It is not necessary to create the folder manually.

## Example usage

```text
FORMULA 1 SESSION ANALYZER
==========================
GP year: 2024
GP or circuit (in English): Monaco
Session (FP1, FP2, FP3, Q, R, SQ or S): Q
Drivers separated by commas (Enter for all): VER, LEC

AVAILABLE DATA
--------------------
 1. Speed along the circuit
 2. Throttle
 3. Brake
 4. Gear
 5. RPM
 6. DRS
 7. GPS trace
 8. Estimated acceleration
 9. Lap times
10. Sector times
11. Tyres and stints
12. Pit stops
13. Weather
14. Positions during the session

Choose the data number: 1
```

In this example, a chart will be shown comparing the speed of Verstappen and Leclerc over the fastest lap of the 2024 Monaco qualifying session.

## Troubleshooting

### `ModuleNotFoundError: No module named 'fastf1'`

Install the libraries in the same Python environment used to run the program:

```powershell
python -m pip install fastf1 matplotlib pandas
```

### The program does not find the GP

Check:

- whether the year was entered correctly;
- whether the GP or circuit name is in English;
- whether the session actually existed at that event;
- whether there is an internet connection.

### There is no data for an option

Some sessions may not have all telemetry, weather, tyre, or position data. In that case, the program reports that the data is not available.

### The chart window does not appear

Check whether Matplotlib is installed correctly:

```powershell
python -m pip install --upgrade matplotlib
```

When running in a remote environment or without a graphical interface, chart options may not work.

## Deactivate the virtual environment

When you are done, you can leave the virtual environment with:

```powershell
deactivate
```

## Files

- `f1.py`: main analyzer
- `f1_cache/`: cache created automatically by FastF1
- `README.md`: project documentation

The old `f1speed.py` is not needed to run the current analyzer, since option 1 in `f1.py` already compares speed along the circuit.
