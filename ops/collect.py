"""Linux host sampler. No shell, Docker client, user input or credentials."""
import json
import shutil
import socket
import ssl
import time
from pathlib import Path

DOMAIN = "cyberlens.app"
OUT = Path("/run/cyberlens")


def cpu():
    values = list(map(int, Path("/proc/stat").read_text().splitlines()[0].split()[1:9]))
    return sum(values), values[3] + values[4]


def sample():
    data = {}
    try:
        total, idle = cpu()
        time.sleep(1)
        end, rest = cpu()
        data["cpu"] = round(100 * (1 - (rest-idle)/(end-total)), 1)
    except (OSError, ValueError, IndexError, ZeroDivisionError):
        pass
    try:
        mem = {line.split(":")[0]: int(line.split()[1]) for line in Path("/proc/meminfo").read_text().splitlines()}
        data["ram"] = round(100 * (1-mem["MemAvailable"]/mem["MemTotal"]), 1)
    except (OSError, ValueError, IndexError, KeyError, ZeroDivisionError):
        pass
    try:
        disk = shutil.disk_usage("/")
        data["disk"] = round(100 * disk.used/disk.total, 1)
        data["uptime"] = int(float(Path("/proc/uptime").read_text().split()[0]))
    except (OSError, ValueError, IndexError, ZeroDivisionError):
        pass
    try:
        with socket.create_connection(("127.0.0.1", 443), timeout=3) as sock:
            with ssl.create_default_context().wrap_socket(sock, server_hostname=DOMAIN) as tls:
                data["tls"] = ssl.cert_time_to_seconds(tls.getpeercert()["notAfter"])
    except (OSError, ValueError, KeyError):
        pass
    try:
        data["dns"] = bool(socket.getaddrinfo(DOMAIN, 443))
    except OSError:
        pass
    try:
        source = Path("/run/cyberlens-docker")
        if 0 <= time.time()-source.stat().st_mtime < 30:
            for line in source.read_text().splitlines():
                name, state, status = line.split("|", 2)
                for service in ("backend", "frontend", "nginx"):
                    if name == "cyberlens-" + service + "-1":
                        if state != "running" or "(unhealthy)" in status:
                            data[service] = False
                        elif service == "nginx" or "(healthy)" in status:
                            data[service] = True
    except (OSError, ValueError):
        pass
    data["at"] = int(time.time())
    return data


if __name__ == "__main__":
    temp = OUT / "status.tmp"
    temp.write_text(json.dumps(sample()))
    temp.replace(OUT / "status.json")
