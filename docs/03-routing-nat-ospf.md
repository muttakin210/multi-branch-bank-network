# 03 — Routing: Multi-area OSPF, NAT/PAT and Dual-ISP Failover

## Layer-3 switching on the MLS

A 3560 routes once you `ip routing`, convert uplinks to **routed ports**
(`no switchport` + IP), and create **SVIs** as VLAN gateways.

| | MLS1 | MLS2 |
|--|------|------|
| Gi0/1 (to Core-RTR) | `10.255.3.1/30` | `10.255.3.5/30` |
| Fa0/1 (to Br1) | `10.255.1.1/30` | `10.255.2.1/30` |
| Fa0/2 (to Br2) | `10.255.1.5/30` | `10.255.2.5/30` |
| Fa0/3 (to BR3) | `10.255.1.9/30` | `10.255.2.9/30` |
| Server SVI | Vlan100 `10.10.10.1/24` | Vlan200 `10.10.30.1/24` |
| Transit SVI | Vlan250 `10.255.0.1/30` | Vlan250 `10.255.0.2/30` |

## Multi-area OSPF (process 1)

Area 0 (backbone) holds both MLSs, both core routers and the branch uplinks. Each
branch LAN is its own area (1/2/3). A branch router touches area 0 **and** its own
area, so it is an **ABR** and summarizes its three VLSM subnets into one `/24`.

| Router | Router-ID | Role |
|--------|-----------|------|
| MLS1 | `1.1.1.1` | backbone, DC1 SVI |
| MLS2 | `2.2.2.2` | backbone, DC2 SVI |
| Core-RTR1 | `3.3.3.3` | backbone, default originate metric **10** (primary) |
| Core-RTR2 | `4.4.4.4` | backbone, default originate metric **20** (backup) |
| Br1-Router | `11.11.11.11` | ABR area 0↔1, `area 1 range 10.20.0.0/24` |
| Br2-Router | `22.22.22.22` | ABR area 0↔2, `area 2 range 10.30.0.0/24` |
| BR3-Router | `33.33.33.33` | ABR area 0↔3, `area 3 range 10.40.0.0/24` |

- `auto-cost reference-bandwidth 1000` on **every** OSPF router so Gigabit links
  are preferred over FastEthernet.
- `passive-interface` on all user-facing SVIs / sub-interfaces (advertise the LAN,
  send no hellos toward PCs).
- If Packet Tracer rejects `default-information originate metric N`, use plain
  `default-information originate` on both cores (both ISPs then used equally).

## NAT / PAT and dual-ISP failover

Each core router marks its ISP side `ip nat outside` and its LAN side `ip nat inside`,
then PAT-overloads every `10.x.x.x` host behind its public interface:

```
access-list 1 permit 10.0.0.0 0.255.255.255
ip nat inside source list 1 interface GigabitEthernet0/0 overload
ip route 0.0.0.0 0.0.0.0 <ISP>
```

Both cores inject a default route into OSPF. Core-RTR1's metric 10 beats
Core-RTR2's metric 20, so **ISP-1 is primary and ISP-2 is backup**. Pull the
ISP-1↔Core-RTR1 cable and OSPF withdraws the better default; traffic fails over to
ISP-2 automatically. The simulated internet host is `8.8.8.8` (INTERNET Loopback0).
