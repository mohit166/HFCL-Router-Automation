"""
HFCL Router Configuration Generator
Main Application
"""

from pathlib import Path
import sys
from calculator import calculate_router_values
from generator import ConfigGenerator
import subprocess


def get_required_input(prompt: str) -> str:
    """
    Ask the user for input until a non-empty value is entered.
    """

    while True:

        value = input(prompt).strip()

        if value:
            return value

        print("❌ This field cannot be empty.\n")


def main():

    print("=" * 45)
    print(" HFCL Router Configuration Generator")
    print("=" * 45)

    hostname = get_required_input("Hostname                 : ")
    management_ip = get_required_input("Management IP            : ")
    loopback = get_required_input("Loopback IP              : ")

    neighbor1 = get_required_input("Neighbour 1              : ")
    neighbor2 = get_required_input("Neighbour 2              : ")

    p2p_desc1 = get_required_input("P2P Description 1        : ")
    p2p_ip1 = get_required_input("P2P IP Address 1         : ")

    p2p_desc2 = get_required_input("P2P Description 2        : ")
    p2p_ip2 = get_required_input("P2P IP Address 2         : ")

    rack_name = get_required_input("Rack Name                : ")
    rack_ip = get_required_input("Rack IP                  : ")

    #
    # Generate calculated values
    #

    try:

        calculated = calculate_router_values(loopback)

    except ValueError as err:

        print(f"\n❌ {err}")

        sys.exit(1)

    #
    # Create one dictionary
    #

    router_data = {

        "hostname": hostname,
        "management_ip": management_ip,
        "loopback": loopback,

        "neighbor1": neighbor1,
        "neighbor2": neighbor2,

        "p2p_desc1": p2p_desc1,
        "p2p_desc2": p2p_desc2,

        "p2p_ip1": p2p_ip1,
        "p2p_ip2": p2p_ip2,

        "rack_name": rack_name,
        "rack_ip": rack_ip,

        **calculated
    }

    #
    # Generate configuration
    #

    output_file = f"output/{hostname}.cfg"

    output_path = Path(output_file)

    if output_path.exists():

        choice = input(
            f"\n⚠ {output_file} already exists.\nOverwrite? (y/n): "
        ).lower()

        if choice != "y":

            print("\nConfiguration generation cancelled.")

            sys.exit(0)

    generator = ConfigGenerator()

    generator.generate(router_data, output_file)

    print("\n" + "=" * 50)
    print(" Configuration Generated Successfully")
    print("=" * 50)

    print(f"Hostname  : {hostname}")
    print(f"Router ID : {router_data['router_id']}")
    print(f"NET ID    : {router_data['net_id']}")
    print(f"RD        : {router_data['rd']}")

    print(f"\nOutput File : {output_file}")

    #
# Copy configuration to File Server
#

    FILE_SERVER = "terauser@172.16.129.51:/home/terauser/ROUTER-CONFIG/"

    try:

        subprocess.run(
            [
                "scp",
                output_file,
                FILE_SERVER
            ],
            check=True
        )

        print("✔ Configuration copied to File Server.")

    except subprocess.CalledProcessError:

        print("⚠ Unable to copy configuration to File Server.")
    
    

if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:

        print("\n\nCancelled by user.")
