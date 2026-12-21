# sr-linux-bgp-state-validator
This repository contains a virtual network lab consisting of two SR_Linux router nodes, connected together logically with BGP. This lab uses a Python automation script, leveraging Netmiko, to automate polling BGP neighbor state for the two routers over SSH, then outputting the result in the shell. This lab can be redeployed using ContainerLab. This repository does not demonstrate how to set up or use ContainerLab.

# Network Topology Diagram
```mermaid
flowchart LR
    subgraph R1["Router1 · AS 65001 · RID 10.1.0.1 · Mgmt 172.20.20.2"]
        direction TB
        R1_INT["<b>Interfaces</b><br/>• <code>ethernet-1/1.0</code>: <code>10.0.12.1/30</code> (up)<br/>• <code>lo0.0</code>: <code>10.1.0.1/32</code> (up)"]
        R1_BGP["<b>BGP (default)</b><br/>• Group: <code>ebgp-peers</code><br/>• Neighbor: <code>10.0.12.2</code> (AS 65002)<br/>• AFI/SAFI: <code>ipv4-unicast</code><br/>• State: <b>established</b> · Rx/Tx: <code>2/2</code><br/>• Export Policy: <code>export-local</code> (local → accept)"]
        R1_INT --- R1_BGP
    end

    subgraph R2["Router2 · AS 65002 · RID 10.2.0.1 · Mgmt 172.20.20.3"]
        direction TB
        R2_INT["<b>Interfaces</b><br/>• <code>ethernet-1/1.0</code>: <code>10.0.12.2/30</code> (up)<br/>• <code>lo0.0</code>: <code>10.2.0.1/32</code> (up)"]
        R2_BGP["<b>BGP (default)</b><br/>• Group: <code>ebgp-peers</code><br/>• Neighbor: <code>10.0.12.1</code> (AS 65001)<br/>• AFI/SAFI: <code>ipv4-unicast</code><br/>• State: <b>established</b> · Rx/Tx: <code>2/2</code><br/>• Export Policy: <code>export-local</code> (local → accept)"]
        R2_INT --- R2_BGP
    end

    R1_INT <===>|"<code>ethernet-1/1</code> ↔ <code>ethernet-1/1</code><br/>Subnet: <code>10.0.12.0/30</code>"| R2_INT
    R1_BGP <===>|"eBGP <code>ipv4-unicast</code> · <b>established</b><br/>AS 65001 ↔ AS 65002"| R2_BGP

```
# Required Python Package
`Netmiko` is the only Python dependency needed to run the lab code.

# Usage
Follow these steps to use this lab in your own virtual environment.

**Note: This assumes you already have Docker and ContainerLab installed and set up in a Linux distro like Debian. This repo does not provide a tutorial on using ContainerLab. Please do research ahead of time if you do not have this set up.**

## Clone Repository
```bash
root@debian:~# git clone https://github.com/kalebmohr/sr-linux-bgp-state-validator
```

## Deploy the ContainerLab
First, drop down into the `clab-srl-bgp-state-lab` directory and locate the `.yml` file.
```bash
(venv) root@debian:~# cd sr-linux-bgp-state-validator/
(venv) root@debian:~/sr-linux-bgp-state-validator# ls
clab-srl-bgp-state-lab	main.py  README.md
(venv) root@debian:~/sr-linux-bgp-state-validator# cd clab-srl-bgp-state-lab/
(venv) root@debian:~/sr-linux-bgp-state-validator/clab-srl-bgp-state-lab# ls
router1-config.cli  router2-config.cli	srl-bgp-lab.clab.yml
```

Next, run the command `sudo containerlab deploy srl-bgp-lab.clab.yml` to deploy the network topology.
```bash
(venv) root@debian:~/sr-linux-bgp-state-validator/clab-srl-bgp-state-lab# sudo containerlab deploy srl-bgp-lab.clab.yml
```

You will see this output:
```bash
14:31:39 INFO Containerlab started version=0.83.0
14:31:39 INFO Parsing & checking topology file=srl-bgp-lab.clab.yml
14:31:39 INFO Creating docker network name=clab IPv4 subnet=172.20.20.0/24 IPv6 subnet=3fff:172:20:20::/64 MTU=0
14:31:39 INFO Creating lab directory path=/root/sr-linux-bgp-state-validator/clab-srl-bgp-state-lab/clab-srl-bgp-lab
14:31:39 INFO Creating container name=Router2-netns
14:31:39 INFO Creating container name=Router1-netns
14:31:40 INFO Creating container name=Router1
14:31:40 INFO Creating container name=Router2
14:31:40 INFO Running postdeploy actions kind=nokia_srlinux node=Router1
14:31:40 INFO Created link: Router1:e1-1 (ethernet-1/1) ▪┄┄▪ Router2:e1-1 (ethernet-1/1)
14:31:40 INFO Running postdeploy actions kind=nokia_srlinux node=Router2
14:31:48 INFO Adding host entries path=/etc/hosts
14:31:48 INFO Adding SSH config for nodes path=/etc/ssh/ssh_config.d/clab-srl-bgp-lab.conf
```

Next, take note of the management IPv4 addresses assigned to each router, as shown below. This may or may not be different to your deployment, depending on how you've set up ContainerLab.
```bash
╭──────────────────────────┬─────────────────────────────┬─────────┬───────────────────╮
│           Name           │          Kind/Image         │  State  │   IPv4/6 Address  │
├──────────────────────────┼─────────────────────────────┼─────────┼───────────────────┤
│ clab-srl-bgp-lab-Router1 │ nokia_srlinux               │ running │ 172.20.20.3       │
│                          │ ghcr.io/nokia/srlinux:24.10 │         │ 3fff:172:20:20::3 │
├──────────────────────────┼─────────────────────────────┼─────────┼───────────────────┤
│ clab-srl-bgp-lab-Router2 │ nokia_srlinux               │ running │ 172.20.20.2       │
│                          │ ghcr.io/nokia/srlinux:24.10 │         │ 3fff:172:20:20::2 │
╰──────────────────────────┴─────────────────────────────┴─────────┴───────────────────╯
(venv) root@debian:~/sr-linux-bgp-state-validator/clab-srl-bgp-state-lab# 
```

## Netmiko Script IP Address Modification
You will need to modify the `main.py` file to match the management IP addresses provided by the ContainerLab deployment output. Once you have deployed ContainerLab, open up the `main.py` file, and look for the following line:
```python
devices = [
    {"device_type": "nokia_srl", "host": "172.20.20.2", "username": "admin", "password": "NokiaSrl1!"},
    {"device_type": "nokia_srl", "host": "172.20.20.3", "username": "admin", "password": "NokiaSrl1!"},
]
```

Modify the value for the `host` key to match the IP addresses in the output.

## Script Execution
Run the `main.py` Python file and analyze its output. If the BGP neighbor state is up on both routers, it will be reported in the output.

```bash
(venv) root@debian:~/sr-linux-bgp-state-validator# python main.py
[172.20.20.2] neighbor 10.0.12.1 is up
[172.20.20.3] neighbor 10.0.12.2 is up
```

# Code Reuse
You are welcome to fork this repository and reuse it for your own purposes. There is no licensing with this codebase whatsoever.

# Security Advisory
While there is valuable use cases for this code solution, it is not recommended to run this standalone version in your production network. The Python script used here contains SSH credentials in plaintext, which is something that should never be stored directly in your automation code. If you intend to reuse the Python code in the script for your own production environment, I recommend that you refactor the code for best practice security. If available, use a key vault and store SSH keys in the vault, and leverage a Python-backed library to securely authenticate to the vault and access the SSH key. For example, if you are a Microsoft Azure cloud shop, use Azure Key Vault. I am not responsible for any security breaches.

# Future Plans
This lab is ongoing for me and will be improved over time. A few ideas I plan to implement in the future include:
* Test result exports to a `.json` file.
* Automated troubleshooting response: if a BGP neighbor goes down, run automatic troubleshooting commands and collect data to send back to the operator for further action.
