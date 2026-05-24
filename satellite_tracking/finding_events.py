from datetime import timedelta
from skyfield.api import load, EarthSatellite, wgs84

# 1. YOUR GEOGRAPHIC LOCATION (Westminster, CO)
LATITUDE_DEG = 39.93801   
LONGITUDE_DEG = -105.002351
ELEVATION_METERS = 1600.0  

# 2. DEFINE YOUR TLE DATA (Example: ISS)
line1 = '1 25544U 98067A   24144.52125530  .00014163  00000-0  25391-3 0  9997'
line2 = '2 25544  51.6409 193.3031 0004396 208.5901 230.1343 15.49504936454552'

# 3. INITIALIZE SKYFIELD OBJECTS
ts = load.timescale()
satellite = EarthSatellite(line1, line2, 'ISS', ts)
observer = wgs84.latlon(LATITUDE_DEG, LONGITUDE_DEG, elevation_m=ELEVATION_METERS)

# 4. SET THE TIME WINDOW (From right now until 24 hours in the future)
t0 = ts.now()
t1 = ts.from_datetime(t0.utc_datetime() + timedelta(days=1))

# 5. FIND THE EVENTS 
# We set altitude_degrees=0.0 to find when it clears your horizon line.
# You can change this to 10.0 or 15.0 if trees/buildings block your low horizon.
times, events = satellite.find_events(observer, t0, t1, altitude_degrees=0.0)

# 6. DISPLAY THE PASSES
print(f"Searching for passes over Westminster between:")
print(f"Start: {t0.utc_strftime('%Y-%m-%d %H:%M:%S UTC')}")
print(f"End:   {t1.utc_strftime('%Y-%m-%d %H:%M:%S UTC')}\n")

if len(times) == 0:
    print("No passes found over your horizon in the next 24 hours.")
else:
    print(f"{'Time (UTC)':<25} | {'Event Type':<25}")
    print("-" * 55)
    
    for ti, event in zip(times, events):
        # Skyfield returns 0 for Rise, 1 for Culminate (Max Alt), and 2 for Set
        event_name = ('🌅 Rises above horizon', '🚀 Highest point (Culmination)', '🌇 Sets below horizon')[event]
        
        # Calculate the exact Alt/Az at this specific event moment
        difference = satellite - observer
        topocentric = difference.at(ti)
        alt, az, _ = topocentric.altaz()
        
        print(f"{ti.utc_strftime('%Y-%m-%d %H:%M:%S'):<25} | {event_name:<25} (Az: {az.degrees:03.1f}°, Alt: {alt.degrees:+02.1f}°)")

