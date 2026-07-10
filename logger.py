from pathlib import Path
from datetime import datetime

LOG_FILE = Path("logs/router_generator.log")


def write_log(status, hostname, message):
    LOG_FILE.parent.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(LOG_FILE, "a") as f:
        f.write(
            f"{timestamp} | {status:<8} | {hostname:<45} | {message}\n"
        )
