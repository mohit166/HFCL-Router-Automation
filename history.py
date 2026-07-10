import csv
import os
from datetime import datetime

HISTORY_FILE = "history/config_history.csv"


def initialize_history():

    os.makedirs("history", exist_ok=True)

    if not os.path.exists(HISTORY_FILE):

        with open(HISTORY_FILE, "w", newline="") as f:

            writer = csv.writer(f)

            writer.writerow([
                "Timestamp",
                "Username",
                "Role",
                "Hostname",
                "Type",
                "Status",
                "Filename"
            ])


def write_history(
    username,
    role,
    hostname,
    job_type,
    status,
    filename
):

    initialize_history()

    with open(HISTORY_FILE, "a", newline="") as f:

        writer = csv.writer(f)

        writer.writerow([
            datetime.now().strftime("%d-%b-%Y %H:%M:%S"),
            username,
            role,
            hostname,
            job_type,
            status,
            filename
        ])


def read_history():

    initialize_history()

    with open(HISTORY_FILE, newline="") as f:

        reader = csv.DictReader(f)

        rows = []

        for row in reader:

            clean_row = {}

            for k, v in row.items():
                clean_row[k.strip()] = v.strip() if isinstance(v, str) else v

            rows.append(clean_row)

    rows.reverse()

    return rows
