import csv
from datetime import datetime

def format_tle_field(val, length, decimal_places, fill_char=' '):
    """Formats a float to a fixed length and decimal places."""
    fmt = f"{{:.{decimal_places}f}}"
    return fmt.format(val).rjust(length, fill_char)

def calculate_checksum(line):
    """Calculates the standard TLE line checksum."""
    checksum = 0
    for char in line[:68]:
        if char.isdigit():
            checksum += int(char)
        elif char == '-':
            checksum += 1
    return checksum % 10

def csv_file_to_tle(input_filename, output_filename):
    with open(input_filename, mode='r', encoding='utf-8') as infile, \
         open(output_filename, mode='w', encoding='utf-8') as outfile:
        
        reader = csv.DictReader(infile)
        
        for row in reader:
            # Skip empty, truncated, or incomplete rows (like the trailing 'MON')
            if not row.get('NORAD_CAT_ID') or not row.get('OBJECT_NAME') or not row.get('EPOCH'):
                continue
                
            name = row['OBJECT_NAME'].strip()[:24]
            norad_id = row['NORAD_CAT_ID'].zfill(5)
            classification = row['CLASSIFICATION_TYPE'] if row['CLASSIFICATION_TYPE'] else 'U'
            
            # --- PARSE OBJECT ID (e.g., 1974-089B) ---
            obj_id = row['OBJECT_ID'].split('-')
            if len(obj_id) > 1:
                # Extracts the last two digits of the launch year string
                launch_yr = obj_id[0][-2:] 
                # Separates numbers from letters in the second part
                launch_num = ''.join(filter(str.isdigit, obj_id[1])).zfill(3)
                launch_piece = ''.join(filter(str.isalpha, obj_id[1])).ljust(3)
            else:
                launch_yr = '00'
                launch_num = '001'
                launch_piece = 'A  '
            
            # --- PARSE AND CALCULATE EPOCH ELEMENTS ---
            epoch_dt = datetime.fromisoformat(row['EPOCH'])
            epoch_yr = str(epoch_dt.year)[-2:]
            day_of_year = epoch_dt.timetuple().tm_yday
            fraction_of_day = (epoch_dt.hour * 3600 + epoch_dt.minute * 60 + epoch_dt.second + epoch_dt.microsecond / 1e6) / 86400.0
            epoch_str = f"{epoch_yr}{format_tle_field(day_of_year + fraction_of_day, 12, 8, '0').strip()}"
            
            # --- FORMAT MOTION DERIVATIVES ---
            n_dot_val = float(row['MEAN_MOTION_DOT'])
            if n_dot_val >= 0:
                n_dot = f"{n_dot_val:.8f}".replace('0.', '.')
            else:
                n_dot = f"-{abs(n_dot_val):.8f}".replace('0.', '.')
            n_dot = n_dot[:10].ljust(10)
            n_ddot = " 00000-0"
            
            # --- PROCESS BSTAR SCIENTIFIC NOTATION TO TLE FORMAT ---
            bstar_val = float(row['BSTAR'])
            if bstar_val == 0:
                bstar_str = " 00000-0"
            else:
                bstar_sign = "-" if bstar_val < 0 else " "
                # Convert to scientific notation string and split to grab the exponent element
                bstar_sci = f"{bstar_val:.5e}".split('e')
                bstar_exp = int(bstar_sci[1]) + 1
                bstar_mant = int(round(abs(bstar_val) / (10**(bstar_exp-1)) * 100000))
                bstar_str = f"{bstar_sign}{str(bstar_mant).zfill(5)}{bstar_exp:+d}"[0:8]

            el_num = row['ELEMENT_SET_NO'].strip().zfill(4)
            inc = format_tle_field(float(row['INCLINATION']), 8, 4)
            raan = format_tle_field(float(row['RA_OF_ASC_NODE']), 8, 4)
            ecc = row['ECCENTRICITY'].replace('.', '')[:7].zfill(7)
            arg_p = format_tle_field(float(row['ARG_OF_PERICENTER']), 8, 4)
            mean_anom = format_tle_field(float(row['MEAN_ANOMALY']), 8, 4)
            mean_motion = format_tle_field(float(row['MEAN_MOTION']), 11, 8)
            rev_epoch = row['REV_AT_EPOCH'].strip().zfill(5)

            # --- CONSTRUCT LINE 1 ---
            l1 = f"1 {norad_id}{classification} {launch_yr}{launch_num}{launch_piece} {epoch_str} {n_dot} {n_ddot} {bstar_str} 0 {el_num}"
            l1 = l1.ljust(68) + str(calculate_checksum(l1))
            
            # --- CONSTRUCT LINE 2 ---
            l2 = f"2 {norad_id} {inc} {raan} {ecc} {arg_p} {mean_anom} {mean_motion}{rev_epoch}"
            l2 = l2.ljust(68) + str(calculate_checksum(l2))
            
            # --- WRITE 3-LINE TLE TO FILE ---
            outfile.write(f"{name}\n")
            outfile.write(f"{l1}\n")
            outfile.write(f"{l2}\n")

# Execute conversion
csv_file_to_tle('260523_celestrak_amateur.csv', '260523_celestrak_amateur.txt')
print("Conversion complete! Data saved to celestrak_amateur.txt.")

