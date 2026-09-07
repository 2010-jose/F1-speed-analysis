from pathlib import Path

import fastf1
import matplotlib.pyplot as plt
import pandas as pd
from fastf1 import plotting


SESSION_OPTIONS = "FP1, FP2, FP3, Q, R, SQ or S"

ANALYSIS_OPTIONS = {
    "1": "Speed along the circuit",
    "2": "Throttle",
    "3": "Brake",
    "4": "Gear",
    "5": "RPM",
    "6": "DRS",
    "7": "GPS trace",
    "8": "Estimated acceleration",
    "9": "Lap times",
    "10": "Sector times",
    "11": "Tyres and stints",
    "12": "Pit stops",
    "13": "Weather",
    "14": "Positions during the session",
}

TELEMETRY_OPTIONS = {
    "1": ("Speed", "Speed (km/h)"),
    "2": ("Throttle", "Throttle (%)"),
    "3": ("Brake", "Brake"),
    "4": ("nGear", "Gear"),
    "5": ("RPM", "RPM"),
    "6": ("DRS", "DRS"),
}


def configure_fastf1():
    """Enable cache in the project folder and set the FastF1 style."""
    cache_dir = Path(__file__).resolve().parent / "f1_cache"
    cache_dir.mkdir(exist_ok=True)
    fastf1.Cache.enable_cache(str(cache_dir))
    plotting.setup_mpl()


def ask_session():
    """Read the basic session details with consistent prompts."""
    while True:
        try:
            year = int(input("GP year: ").strip())
            break
        except ValueError:
            print("Enter a valid year, for example, 2024.")

    grand_prix = input("GP or circuit (in English): ").strip()
    session_name = input(f"Session ({SESSION_OPTIONS}): ").strip().upper()
    return year, grand_prix, session_name


def choose_analysis():
    print("\nAVAILABLE DATA")
    print("-" * 20)
    for number, description in ANALYSIS_OPTIONS.items():
        print(f"{number:>2}. {description}")

    while True:
        choice = input("\nChoose the data number: ").strip()
        if choice in ANALYSIS_OPTIONS:
            return choice
        print("Invalid option. Choose a number from the list.")


def choose_drivers(session):
    """Allow comparing all drivers or only a few of them."""
    drivers = list(session.drivers)
    print("\nAVAILABLE DRIVERS")
    print(", ".join(drivers))
    selected = input("Drivers separated by commas (Enter for all): ").strip()

    if not selected:
        return drivers

    selected_drivers = [driver.strip().upper() for driver in selected.split(",")]
    valid_drivers = [driver for driver in selected_drivers if driver in drivers]
    invalid_drivers = [driver for driver in selected_drivers if driver not in drivers]
    if invalid_drivers:
        print(f"Ignored drivers: {', '.join(invalid_drivers)}")
    if valid_drivers:
        return valid_drivers

    print("No valid drivers were informed. Using all drivers.")
    return drivers


def fastest_telemetry(session, driver):
    """Return the telemetry from the fastest lap for a driver."""
    laps = session.laps.pick_driver(driver)
    if laps.empty:
        return None, None

    fastest_lap = laps.pick_fastest()
    if fastest_lap.empty:
        return None, None
    return fastest_lap, fastest_lap.get_telemetry().add_distance()


def team_color(lap, session):
    """Get the official team color with a fallback for incomplete sessions."""
    try:
        return fastf1.plotting.get_team_color(lap["Team"], session=session)
    except (KeyError, TypeError, ValueError):
        return None


def plot_telemetry(session, drivers, metric):
    """Compare a telemetry metric on each driver's fastest lap."""
    column, label = TELEMETRY_OPTIONS[metric]
    figure, axis = plt.subplots(figsize=(12, 6))
    plotted = 0

    for driver in drivers:
        try:
            lap, telemetry = fastest_telemetry(session, driver)
            if telemetry is None or column not in telemetry:
                print(f"No {label.lower()} data for {driver}.")
                continue

            color = team_color(lap, session)
            axis.plot(
                telemetry["Distance"],
                telemetry[column],
                label=driver,
                color=color,
                alpha=0.85,
            )
            plotted += 1
        except Exception as error:
            print(f"Could not process {driver}: {error}")

    if not plotted:
        print("No telemetry data could be displayed.")
        return
    format_plot(axis, session, label, "Distance (m)")
    axis.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.show()


def plot_gps(session, drivers):
    """Draw the X/Y trace of each driver's fastest lap."""
    figure, axis = plt.subplots(figsize=(10, 8))
    plotted = 0

    for driver in drivers:
        try:
            lap, telemetry = fastest_telemetry(session, driver)
            if telemetry is None or not {"X", "Y"}.issubset(telemetry.columns):
                continue
            axis.plot(
                telemetry["X"],
                telemetry["Y"],
                label=driver,
                color=team_color(lap, session),
            )
            plotted += 1
        except Exception as error:
            print(f"Could not process the GPS trace for {driver}: {error}")

    if not plotted:
        print("No GPS trace could be displayed.")
        return
    axis.set_title("Fastest-lap GPS trace")
    axis.set_xlabel("X coordinate")
    axis.set_ylabel("Y coordinate")
    axis.axis("equal")
    axis.grid(True, linestyle="--", alpha=0.4)
    axis.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
    figure.tight_layout()
    plt.show()


def plot_acceleration(session, drivers):
    """Estimate longitudinal acceleration from speed and time."""
    figure, axis = plt.subplots(figsize=(12, 6))
    plotted = 0

    for driver in drivers:
        try:
            lap, telemetry = fastest_telemetry(session, driver)
            if telemetry is None or not {"Speed", "Time"}.issubset(telemetry.columns):
                continue
            seconds = telemetry["Time"].dt.total_seconds()
            acceleration = (telemetry["Speed"] / 3.6).diff() / seconds.diff()
            acceleration = acceleration.replace([float("inf"), -float("inf")], pd.NA)
            axis.plot(
                telemetry["Distance"],
                acceleration,
                label=driver,
                color=team_color(lap, session),
            )
            plotted += 1
        except Exception as error:
            print(f"Could not calculate acceleration for {driver}: {error}")

    if not plotted:
        print("Acceleration could not be calculated.")
        return
    format_plot(axis, session, "Estimated acceleration (m/s²)", "Distance (m)")
    axis.axhline(0, color="black", linewidth=0.8)
    axis.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.show()


def format_plot(axis, session, ylabel, xlabel):
    event_name = session.event.get("EventName", "GP")
    axis.set_title(f"{ylabel} by distance\n{event_name}")
    axis.set_xlabel(xlabel)
    axis.set_ylabel(ylabel)
    axis.grid(True, linestyle="--", alpha=0.4)
    axis.figure.tight_layout()


def print_lap_times(session, drivers):
    columns = ["Driver", "LapNumber", "LapTime", "Compound", "TyreLife"]
    data = session.laps.pick_drivers(drivers)[columns].dropna(subset=["LapTime"])
    if data.empty:
        print("No lap times are available.")
        return
    data = data.sort_values("LapTime").head(30).copy()
    data["LapTime"] = data["LapTime"].dt.total_seconds().round(3)
    print("\nBEST LAPS (seconds)\n")
    print(data.to_string(index=False))


def print_sector_times(session, drivers):
    columns = ["Driver", "LapNumber", "Sector1Time", "Sector2Time", "Sector3Time"]
    data = session.laps.pick_drivers(drivers)[columns].dropna(how="all")
    if data.empty:
        print("No sector times are available.")
        return
    for column in columns[2:]:
        data[column] = data[column].dt.total_seconds().round(3)
    data = data.sort_values(columns[2:]).groupby("Driver", as_index=False).first()
    print("\nBEST SECTOR TIMES FOR EACH DRIVER (seconds)\n")
    print(data.to_string(index=False))


def print_stints(session, drivers):
    columns = ["Driver", "Stint", "Compound", "TyreLife", "LapNumber"]
    data = session.laps.pick_drivers(drivers)[columns].dropna(subset=["Stint"])
    if data.empty:
        print("No tyre data is available.")
        return
    summary = data.groupby(columns[:3], dropna=False).agg(
        Initial_lap=("LapNumber", "min"),
        Final_lap=("LapNumber", "max"),
        Laps=("LapNumber", "count"),
        Final_tyre_life=("TyreLife", "max"),
    ).reset_index()
    print("\nTYRES AND STINTS\n")
    print(summary.to_string(index=False))


def print_pit_stops(session, drivers):
    columns = ["Driver", "LapNumber", "PitInTime", "PitOutTime"]
    data = session.laps.pick_drivers(drivers)[columns]
    data = data[data[["PitInTime", "PitOutTime"]].notna().any(axis=1)]
    if data.empty:
        print("No pit stops were recorded in this session.")
        return
    print("\nPIT STOPS\n")
    print(data.to_string(index=False))


def print_weather(session):
    weather = session.weather_data
    if weather is None or weather.empty:
        print("No weather data is available for this session.")
        return
    columns = [
        column for column in [
            "Time", "AirTemp", "Humidity", "Pressure", "Rainfall",
            "TrackTemp", "WindDirection", "WindSpeed",
        ] if column in weather.columns
    ]
    print("\nSESSION WEATHER\n")
    print(weather[columns].describe().round(2).to_string())


def plot_positions(session, drivers):
    figure, axis = plt.subplots(figsize=(12, 6))
    plotted = 0
    for driver in drivers:
        data = session.laps.pick_driver(driver)
        if "Position" not in data or data["Position"].dropna().empty:
            continue
        axis.plot(data["LapNumber"], data["Position"], marker=".", label=driver)
        plotted += 1
    if not plotted:
        print("No positions were recorded in this session.")
        return
    axis.set_title("Position evolution")
    axis.set_xlabel("Lap number")
    axis.set_ylabel("Position")
    axis.invert_yaxis()
    axis.grid(True, linestyle="--", alpha=0.4)
    axis.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
    figure.tight_layout()
    plt.show()


def analyze(session, drivers, choice):
    """Run the analysis selected by the user."""
    if choice in TELEMETRY_OPTIONS:
        plot_telemetry(session, drivers, choice)
    elif choice == "7":
        plot_gps(session, drivers)
    elif choice == "8":
        plot_acceleration(session, drivers)
    elif choice == "9":
        print_lap_times(session, drivers)
    elif choice == "10":
        print_sector_times(session, drivers)
    elif choice == "11":
        print_stints(session, drivers)
    elif choice == "12":
        print_pit_stops(session, drivers)
    elif choice == "13":
        print_weather(session)
    elif choice == "14":
        plot_positions(session, drivers)


def main():
    configure_fastf1()
    print("FORMULA 1 SESSION ANALYZER")
    print("=" * 26)
    year, grand_prix, session_name = ask_session()

    try:
        print("\nLoading the session. This may take some time on the first run...")
        session = fastf1.get_session(year, grand_prix, session_name)
        session.load()
    except Exception as error:
        print(f"The session could not be loaded: {error}")
        return

    drivers = choose_drivers(session)
    choice = choose_analysis()
    print("\nProcessing data...\n")
    analyze(session, drivers, choice)
    print("\nAnalysis completed.")


if __name__ == "__main__":
    main()
