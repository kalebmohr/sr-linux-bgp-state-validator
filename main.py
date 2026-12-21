"""
Author: Kaleb Mohr
Date: 12/21/2026
Purpose: This automation script connects to two SR Linux routers in a ContainerLab topology.
It then runs the command show network-instances protocols bgp neighbor to verify that the BGP neighbor is up on both routers.
If the router BGP peering neighbor is up, it reports this in the text output.
Note - this script will likely be changed as I work on other features such as basic troubleshooting commands later.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
from netmiko import ConnectHandler

"""
List of routers to connect to. Change the IP addresses to match the IPs assigned by ContainerLab after deployment.
"""

devices = [
    {"device_type": "nokia_srl", "host": "172.20.20.2", "username": "admin", "password": "NokiaSrl1!"},
    {"device_type": "nokia_srl", "host": "172.20.20.3", "username": "admin", "password": "NokiaSrl1!"},
]


"""
Function to define parsing for BGP neighbor state.
"""

def print_up_neighbors(host: str, text: str) -> None:
    for line in text.splitlines():
        if "|" in line and "established" in line.lower():
            cols = [c.strip() for c in line.strip("|").split("|")]
            if len(cols) >= 6 and cols[5].lower() == "established":
                print(f"[{host}] neighbor {cols[1]} is up")


"""
Function to poll both devices with the show network-instance protocols bgp neighbor command.
"""
def poll_device(device: dict) -> tuple[str, str]:
    with ConnectHandler(**device) as conn:
        output = conn.send_command("show network-instance protocols bgp neighbor")
    return device["host"], output

"""
Function to run the command against the routers inividually.
"""
def runBgpCommand() -> None:
    with ThreadPoolExecutor(max_workers=len(devices)) as executor:
        futures = [executor.submit(poll_device, dev) for dev in devices]
        for future in as_completed(futures):
            host, output = future.result()
            print_up_neighbors(host, output)


if __name__ == "__main__":
    runBgpCommand()
