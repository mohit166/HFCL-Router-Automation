import os
import zipfile
from datetime import datetime

BACKUP_FOLDER = "backup"


def create_backup():

    os.makedirs(BACKUP_FOLDER, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    filename = f"HFCL_Backup_{timestamp}.zip"

    backup_path = os.path.join(BACKUP_FOLDER, filename)

    folders = [
        "output",
        "uploads",
        "history",
        "logs"
    ]

    with zipfile.ZipFile(
        backup_path,
        "w",
        zipfile.ZIP_DEFLATED
    ) as zipf:

        for folder in folders:

            if os.path.exists(folder):

                for root, dirs, files in os.walk(folder):

                    for file in files:

                        filepath = os.path.join(root, file)

                        arcname = os.path.relpath(filepath)

                        zipf.write(filepath, arcname)

    return filename
