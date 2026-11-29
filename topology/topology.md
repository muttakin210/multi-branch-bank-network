# Topology & Layer Model

## Three-layer design

| Layer | Devices | Job |
|-------|---------|-----|
| **Core** | INTERNET (Cloud), ISP-1, ISP-2, Core-RTR1, Core-RTR2 | Internet edge, NAT, fast transport |
| **Distribution** | Multilayer Switch1/2, Switch4, Switch5 (server farm) | OSPF, inter-VLAN routing, EtherChannel, VTP |
| **Access** | Br1/Br2/BR3 routers, Switch1/2/3, PCs, laptops | user VLANs, DHCP, ACLs, port-security |

## Logical diagram

```
                         INTERNET (Loopback0 8.8.8.8)
                        /                          \
                 100.64.1.0/30                100.64.2.0/30
                      |                              |
                    ISP-1                          ISP-2
                      | 203.0.113.0/30              | 198.51.100.0/30
                  Core-RTR1 (NAT)              Core-RTR2 (NAT)
                      | 10.255.3.0/30               | 10.255.3.4/30
                      |                              |
   DC1 servers      MLS1 ============ Po1 ========= MLS2      DC2 servers
   (VLAN100)      (VTP srv)   4x LACP, VLAN250    (VTP cli)   (VLAN200)
   WEB/MAIL ---- Switch4      10.255.0.0/30        Switch5 ---- DB/App/Backup
   10.10.10.0/24    \         \      X      /        /    10.10.30.0/24
                     \         \    / \    /        /
                      +--- Fa0/1-3 routed /30s (area 0) ---+
                         |             |             |
                     Br1-Router    Br2-Router    BR3-Router     (OSPF ABRs)
                      (area 1)      (area 2)      (area 3)
                         | Gi0/2 trunk  |             |
                     Switch1        Switch2       Switch3        (VTP transparent)
                    CTG 10.20      SYL 10.30     RAJ 10.40
                    VLAN10 Staff /25 · VLAN20 ATM /27 · VLAN30 Guest /26
```

## Redundancy

- **Dual ISP** — Core-RTR1/ISP-1 primary (OSPF default metric 10), Core-RTR2/ISP-2
  backup (metric 20). Cable-pull on ISP-1 fails over automatically.
- **Dual multilayer core** — MLS1/MLS2 joined by a 4-link LACP Po1; RPVST+ roots
  split per data centre.
- **Dual-homed branches** — each branch router uplinks to **both** MLS1 and MLS2
  (area 0); losing one MLS uplink reroutes via the other through OSPF.

See [`../diagrams/reference-topology.png`](../diagrams/reference-topology.png) and
[`../diagrams/topology-labeled.png`](../diagrams/topology-labeled.png).
