import os
import fastf1
from fastf1 import plotting
import matplotlib.pyplot as plt

# 1. Configure environment and enable cache (REQUIRED)
# Create a folder named 'f1_cache' in your current directory to avoid slow downloads
cache_dir = 'Fast F1/f1_cache'
os.makedirs(cache_dir, exist_ok=True)
fastf1.Cache.enable_cache(cache_dir)

# 2. Set up FastF1's default plotting style
plotting.setup_mpl()

# User inputs (translated to English)
country = input("Enter the country or venue name of the GP (in English): ")
year = int(input("Enter the year of the GP: "))
activity = input("Which session do you want to analyze? (FP1, FP2, FP3, Q, R): ")

print("Fetching session data... This may take a while.")

# 3. Load a session (Year, Grand Prix, Session)
session = fastf1.get_session(year, country, activity)
session.load()

# 4. Get list of all unique drivers who participated in the session
drivers = session.drivers

# 5. Allow selecting drivers to analyze
print("Available drivers in the session:")
print(', '.join(drivers))
selected = input("Enter drivers to analyze, separated by commas (or press Enter for all): ").strip()
if selected:
    selected_drivers = [d.strip() for d in selected.split(',') if d.strip()]
    # accept uppercase abbreviations or full names, keeping only the valid ones
    selected_drivers = [d for d in selected_drivers if d in drivers]
    if not selected_drivers:
        print("No valid drivers were provided. All available drivers will be analyzed.")
        selected_drivers = list(drivers)
else:
    selected_drivers = list(drivers)

# 6. Create the speed comparison plot
fig, ax = plt.subplots()

print("Processing telemetry for selected drivers...")

# 7. Loop to collect data and plot each selected driver
for driver in selected_drivers:
    try:
        # Filter laps for the current driver
        laps = session.laps.pick_driver(driver)
        
        # Skip driver if they have no recorded laps
        if laps.empty:
            continue
            
        # Get the fastest lap and its telemetry
        fastest_lap = laps.pick_fastest()
        telemetry = fastest_lap.get_telemetry()
        
        # Get the driver's team official color using the library
        team_color = fastf1.plotting.get_team_color(fastest_lap['Team'], session=session)
        
        # Plot distance vs speed using the official color
        ax.plot(telemetry['Distance'], telemetry['Speed'], label=driver, color=team_color, alpha=0.8)
        
    except Exception as e:
        # Prevent the script from crashing if a specific driver has invalid telemetry data
        print(f"Could not load telemetry for driver {driver}: {e}")

# 8. Customize the overall plot
ax.set_xlabel('Distance (meters)')
ax.set_ylabel('Speed (km/h)')
ax.set_title(f"Full Grid Speed Comparison\n{session.event['EventName']} {session.event['EventDate'].year}")
ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', borderaxespad=0) # Move the legend outside the plot to avoid clutter
ax.grid(True, linestyle='--')

# Adjust margins so the legend fits nicely
plt.tight_layout()

# Show the plot
plt.show()
