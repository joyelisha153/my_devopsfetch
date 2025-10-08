import os
import re

def get_nginx(domain="all"):
    path = "/etc/nginx/sites-enabled/default"

    # Handle missing Nginx gracefully
    if not os.path.exists(path):
        return [{"Domain": "Nginx not installed or config missing", "Port": "-", "Status": "Skipped"}]

    try:
        with open(path, "r") as f:
            config = f.read()
    except Exception as e:
        return [{"Domain": "Error reading Nginx config", "Port": "-", "Status": str(e)}]

    # Find all server blocks
    blocks = re.findall(r"server\s*\{.*?\}", config, re.DOTALL)
    data = []

    for block in blocks:
        # Extract server_name(s) and listen port(s)
        server_names = re.findall(r"server_name\s+([^;]+);", block)
        listen_ports = re.findall(r"listen\s+(\d+);", block)

        # If either missing, skip this block
        if not server_names or not listen_ports:
            continue

        for name in server_names:
            for port in listen_ports:
                entry = {"Domain": name.strip(), "Port": port.strip(), "Status": "OK"}
                data.append(entry)

    if not data:
        return [{"Domain": "No server blocks found", "Port": "-", "Status": "OK"}]

    if domain == "all":
        return data

    # Filter by domain substring
    return [entry for entry in data if domain in entry["Domain"]]
