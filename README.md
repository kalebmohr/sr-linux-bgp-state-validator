# sr-linux-bgp-state-validator
A network automation lab, testing BGP neighbor state, for two SR Linux routers in a virtual network lab. This lab is deployable using ContainerLab.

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
