# Bank Enterprise Network — Dual-ISP Core + 3 Branches (Cisco Packet Tracer)

A complete, **buildable** multi-branch bank network: dual-ISP Internet edge with
NAT failover, a redundant dual-multilayer core, two data-centre server farms, and
three city branches (Chattogram, Sylhet, Rajshahi) each segmented into **Staff /
ATM / Guest** VLANs. Built for **Cisco Packet Tracer 8.x** and written the way it
would ship on real gear.

![Platform](https://img.shields.io/badge/Cisco-Packet%20Tracer%208.x-1BA0D7)
![Routing](https://img.shields.io/badge/Routing-Multi--area%20OSPF-success)
![Switching](https://img.shields.io/badge/Switching-VTP%20%7C%20RPVST%2B%20%7C%20EtherChannel-orange)
![Edge](https://img.shields.io/badge/Edge-Dual--ISP%20NAT%20failover-blueviolet)
![Security](https://img.shields.io/badge/Security-ACL%20%7C%20Port--security%20%7C%20SSH-informational)
![Status](https://img.shields.io/badge/Status-Built%20%26%20verified%20working-success)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Topology

**Built and verified in Cisco Packet Tracer** — hosts pull DHCP and reach the
internet (8.8.8.8), the server farm, and other branches; multi-area OSPF fully
converged end to end with the default route injected everywhere.

![Live topology](diagrams/live-topology.png)

The design reference and a labeled engineering view (every device, port and cable
type) are in [`diagrams/reference-topology.png`](diagrams/reference-topology.png)
and [`diagrams/topology-labeled.png`](diagrams/topology-labeled.png); the logical
diagram and layer model are in [`topology/topology.md`](topology/topology.md).

```
INTERNET (8.8.8.8)
   |            |
 ISP-1        ISP-2                         Internet edge, NAT/PAT, dual-ISP failover
   |            |
Core-RTR1    Core-RTR2
   |            |
  MLS1 ====Po1==== MLS2    (4x LACP EtherChannel, VTP, RPVST+, L3 SVIs)
  |  \   X cross   /  |
Sw4  \           /  Sw5    Switch4 = WEB/MAIL (DC1) · Switch5 = DB/App/Backup (DC2)
      Br1  Br2  BR3        each branch dual-homed to BOTH MLS (OSPF ABR)
       |    |    |
      Sw1  Sw2  Sw3        access switches: Staff/ATM/Guest VLANs, port-security
```

## What this demonstrates

| # | Topic | Where |
|---|-------|-------|
| 1 | **VLAN & 802.1Q trunking** | branch VLAN 10/20/30; HQ VLAN 99/100/200/250 |
| 2 | **VTP** | MLS1 server; MLS2/Switch4/Switch5 clients; branch switches transparent |
| 3 | **Inter-VLAN routing (2 ways)** | router-on-a-stick (branches) + SVIs (multilayer switches) |
| 4 | **Layer-3 switching** | `ip routing` + routed ports on MLS1/MLS2 |
| 5 | **Multi-area OSPF** | area 0 core, area 1/2/3 branches, ABR summarization, default origination |
| 6 | **VLSM & subnetting** | /25, /26, /27 inside each branch /24; /30 point-to-point links |
| 7 | **EtherChannel (LACP)** | 4 links MLS1↔MLS2 bundled into Po1 |
| 8 | **STP (Rapid-PVST+)** | root-bridge placement per data centre, PortFast |
| 9 | **DHCP, NAT/PAT, dual ISP** | branch-router DHCP pools; core-router NAT + failover |
| 10 | **Security** | extended ACLs (ATM/Guest policy), port-security, SSH, unused-port shutdown |

## Repository layout

```
multi-branch-bank-network/
├── README.md
├── diagrams/            reference + labeled topology images
├── topology/            logical topology & layer model
├── docs/                design docs: IP/VLSM, VLAN/VTP/STP, routing/NAT/OSPF,
│                        security, and the phased Packet Tracer build guide
├── configs/             paste-ready IOS configs for all 15 devices
├── verification/        phase checkpoints + final test matrix
└── automation/          optional Netmiko/Ansible/NAPALM (real IOS, not PT)
```

## Quick start (Packet Tracer)

1. Read [`docs/01-ip-plan-vlsm.md`](docs/01-ip-plan-vlsm.md) and [`topology/topology.md`](topology/topology.md).
2. Follow [`docs/05-build-guide.md`](docs/05-build-guide.md): place devices, cable the exact ports, paste configs **in order**.
3. Paste each [`configs/<DEVICE>.cfg`](configs/) into the device CLI (top to bottom). **MLS1 first** (VTP server); Switch4/Switch5 are pasted in two parts (wait for VTP).
4. Set servers static and every PC/laptop to DHCP, then run the drills in [`verification/test-plan.md`](verification/test-plan.md).

> **Note on the `.pkt` file:** the Packet Tracer save format is a proprietary binary
> that can only be produced inside the Packet Tracer app, so it is not generated here.
> The build guide + configs let you assemble an identical `.pkt` in ~40 minutes;
> save it to the repo root if you want to ship the binary too.

## Addressing at a glance

| Block | Use |
|-------|-----|
| `10.20.0.0/24` | Branch1 CTG → VLAN10 `/25`, VLAN30 `/26`, VLAN20 `/27` |
| `10.30.0.0/24` | Branch2 SYL (same VLSM split) |
| `10.40.0.0/24` | Branch3 RAJ (same VLSM split) |
| `10.10.10.0/24` | DC1 servers (WEB .10, MAIL .11) — VLAN 100, gw MLS1 SVI |
| `10.10.30.0/24` | DC2 servers (DB .10, App .11, Backup .12) — VLAN 200, gw MLS2 SVI |
| `10.255.0.0/16` | internal `/30` point-to-point links (OSPF transit) |
| `203.0.113.0/30`, `198.51.100.0/30` | public links to ISP-1 / ISP-2 |
| `100.64.0.0/10` | ISP↔INTERNET links; `8.8.8.8` = simulated internet host |

## Credentials used in the lab configs

enable `class` · console `cisco` · SSH `admin`/`admin123` · VTP domain `BANK`/`vtp123`
— **lab values; rotate before any real use.** SSHv2 only; VTY restricted to SSH.

---

*Built from a phased Packet Tracer lab guide. Author: muttakin210 · Licensed MIT.*
