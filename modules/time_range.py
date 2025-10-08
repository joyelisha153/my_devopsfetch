import subprocess
from datetime import datetime, timedelta

def get_activities(*args):
    """
    Supports:
    - Relative range: get_activities("24h") or get_activities("7d")
    - Absolute range: get_activities("YYYY-MM-DD HH:MM", "YYYY-MM-DD HH:MM")
    """
    now = datetime.now()

    # Determine start and end times
    if len(args) == 1:
        # Relative range mode
        range_str = args[0]
        if range_str.endswith("h"):
            start_time = now - timedelta(hours=int(range_str[:-1]))
            end_time = now
        elif range_str.endswith("d"):
            start_time = now - timedelta(days=int(range_str[:-1]))
            end_time = now
        else:
            return [{"Error": "Invalid time format. Use '24h' or '7d'"}]
    elif len(args) == 2:
        # Absolute range mode
        try:
            start_time = datetime.strptime(args[0], "%Y-%m-%d %H:%M")
            end_time = datetime.strptime(args[1], "%Y-%m-%d %H:%M")
        except ValueError:
            return [{"Error": "Invalid datetime format. Use 'YYYY-MM-DD HH:MM'"}]
    else:
        return [{"Error": "Invalid number of arguments"}]

    # Run 'last -F' to get full login records
    try:
        result = subprocess.run(["last", "-F"], capture_output=True, text=True)
        lines = result.stdout.splitlines()
    except Exception as e:
        return [{"Error": f"Failed to run last command: {str(e)}"}]

    filtered = []
    for line in lines:
        parts = line.split()
        if len(parts) < 5:
            continue
        try:
            # Extract full login time string from 'last -F'
            login_time_str = " ".join(parts[4:9])  # e.g., "Wed Oct  8 09:47:50 2025"
            login_time = datetime.strptime(login_time_str, "%a %b %d %H:%M:%S %Y")
            if start_time <= login_time <= end_time:
                filtered.append({"Login Time": login_time_str, "User": parts[0]})
        except Exception:
            continue

    return filtered if filtered else [{"Message": "No data found in the given range"}]
