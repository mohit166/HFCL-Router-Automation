import subprocess
import os

FILE_SERVER = "terauser@172.16.129.51:/home/terauser/ROUTER-CONFIG/"


def is_server_reachable():

    try:

        subprocess.run(

            [
                "ssh",
                "-o",
                "BatchMode=yes",
                "-o",
                "ConnectTimeout=5",
                "terauser@172.16.129.51",
                "exit"
            ],

            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True

        )

        return True

    except subprocess.CalledProcessError:

        return False

    except Exception:

        return False


def sync_file(filepath):

    if not os.path.exists(filepath):

        return False, "File not found"

    if not is_server_reachable():

        return False, "File server unreachable"

    try:

        subprocess.run(

            [
                "scp",
                filepath,
                FILE_SERVER
            ],

            check=True

        )

        return True, "Synced successfully"

    except Exception as e:

        return False, str(e)
