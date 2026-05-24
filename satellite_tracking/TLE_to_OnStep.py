import time
import socket
from skyfield.api import load, EarthSatellite

# --- CONFIGURATION ---
ONSTEP_IP = '192.168.0.1'  # Change to your OnStep's IP address
ONSTEP_PORT = 9992        # Standard OnStep Wi-Fi port
UPDATE_INTERVAL = 1.0     # How often to update the mount (seconds)

# Example TLE (ISS)
line1 = '1 25544U 98067A   24144.52125530  .00014163  00000-0  25391-3 0  9997'
line2 = '2 25544  51.6409 193.3031 0004396 208.5901 230.1343 15.49504936454552'

# --- INITIALIZATION ---
ts = load.timescale()
satellite = EarthSatellite(line1, line2, 'ISS', ts)

def format_lx200_coords(ra, dec):
    """Formats Skyfield RA/Dec into LX200 protocol strings."""
    ra_hours = int(ra.hours)
    ra_minutes = int((ra.hours - ra_hours) * 60)
    ra_seconds = int(((ra.hours - ra_hours) * 60 - ra_minutes) * 60)
    ra_str = f"{ra_hours:02d}:{ra_minutes:02d}:{ra_seconds:02d}"
    
    dec_deg = int(dec.degrees)
    dec_minutes = int(abs(dec.degrees - dec_deg) * 60)
    dec_seconds = int((abs(dec.degrees - dec_deg) * 60 - dec_minutes) * 60)
    sign = '+' if dec.degrees >= 0 else '-'
    dec_str = f"{sign}{abs(dec_deg):02d}*{dec_minutes:02d}:{dec_seconds:02d}"
    
    return ra_str, dec_str

def send_wifi_cmd(sock, cmd):
    """Sends an LX200 command via TCP socket."""
    full_cmd = f"{cmd}#".encode('ascii')
    sock.sendall(full_cmd)
    
    # Optional: read response if the command expects one (e.g., :Sr and :Sd return '1')
    # sock.recv(1)

# --- MAIN LOOP ---
try:
    print(f"Connecting to OnStep Wi-Fi at {ONSTEP_IP}:{ONSTEP_PORT}...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(5.0)  # 5-second timeout for connection
        s.connect((ONSTEP_IP, ONSTEP_PORT))
        print("Connected! Tracking satellite (Press Ctrl+C to stop)...")
        
        while True:
            # 1. Calculate current celestial position
            t = ts.now()
            geocentric = satellite.at(t)
            ra, dec, _ = geocentric.radec()
            
            # 2. Format for LX200 protocol
            ra_str, dec_str = format_lx200_coords(ra, dec)
            
            # 3. Send coordinates to OnStep
            send_wifi_cmd(s, f":Sr{ra_str}")
            send_wifi_cmd(s, f":Sd{dec_str}")
            
            # 4. Command the mount to track/slew to these coordinates
            send_wifi_cmd(s, ":MS")
            
            print(f"Sent over Wi-Fi -> RA: {ra_str} | Dec: {dec_str}")
            time.sleep(UPDATE_INTERVAL)

except socket.timeout:
    print("Connection timed out. Check your OnStep IP and Wi-Fi network.")
except ConnectionRefusedError:
    print("Connection refused. Is OnStep turned on and port 9992 open?")
except KeyboardInterrupt:
    print("\nTracking stopped by user.")

