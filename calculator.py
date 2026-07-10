"""
calculator.py

Utility functions for generating router configuration values.
"""

import ipaddress


def generate_router_id(loopback: str) -> str:
    """
    Router ID is the same as the loopback IP.
    """
    return loopback


def generate_rd(loopback: str) -> str:
    """
    Generate Route Distinguisher.

    Example:
        Input : 10.152.11.236
        Output: 10.152.11.236:1000
    """
    return f"{loopback}:1000"


def generate_loopback_network(loopback: str) -> str:
    """
    Convert loopback IP into /32 network.

    Example:
        Input : 10.152.11.236
        Output: 10.152.11.236/32
    """
    return f"{loopback}/32"


def generate_netid(loopback: str) -> str:
    """
    Convert Loopback IP to ISIS NET ID.

    Example:
        10.152.11.236
        ->
        49.0001.0101.5201.1236.00
    """

    ip = ipaddress.IPv4Address(loopback)
    o1, o2, o3, o4 = map(int, str(ip).split("."))

    if o1 != 10 or o2 != 152:
        raise ValueError("Loopback must be in the 10.152.x.x range.")

    tt = o3 // 10
    p = o3 % 10

    return f"49.0001.0101.52{tt:02d}.{p}{o4:03d}.00"

if __name__ == "__main__":

    loopback = "10.152.11.236"

    print("Router ID :", generate_router_id(loopback))
    print("RD        :", generate_rd(loopback))
    print("Loopback  :", generate_loopback_network(loopback))
    print("NET ID    :", generate_netid(loopback))

def calculate_router_values(loopback: str) -> dict:
    """
    Generate all calculated router values from a loopback IP.
    """

    return {
        "router_id": generate_router_id(loopback),
        "rd": generate_rd(loopback),
        "loopback_network": generate_loopback_network(loopback),
        "net_id": generate_netid(loopback),
    }
