# 05 — Packet Tracer Build Guide (phased)

> Target: **Cisco Packet Tracer 8.x**. Build in phases; each phase ends with a
> checkpoint — don't move on until it works. A `.pkt` binary can only be made
> inside the PT app, so you build the canvas once from this guide and paste the
> configs from [`../configs/`](../configs/).

## Phase 1 — Place the devices

Set each device's **Display Name** (Config tab) to match the diagram.

| Diagram name | PT model | Where | Qty |
|--------------|----------|-------|----:|
| INTERNET (Cloud) | Router **2911** | Routers | 1 |
| ISP-1, ISP-2 | Router **2911** | Routers | 2 |
| Core-RTR1, Core-RTR2 | Router **2911** | Routers | 2 |
| Br1-Router, Br2-Router, BR3-Router | Router **2911** | Routers | 3 |
| Multilayer Switch1/2 (MLS1/MLS2) | Switch **3560-24PS** | Switches | 2 |
| Switch1–Switch5 | Switch **2960-24TT** | Switches | 5 |
| WEB, MAIL, DB, App, Backup | **Server-PT** | End Devices | 5 |
| PC0–PC9 | **PC-PT** | End Devices | 9 |
| Laptop0–Laptop8 | **Laptop-PT** | End Devices | 9 |

> Packet Tracer's Cloud-PT cannot route, so use a **2911 as the "Cloud"/INTERNET**
> with Loopback0 `8.8.8.8`. The 2911's three Gi ports are exactly what the branch
> routers need — no extra modules.

## Phase 2 — Cabling (use the exact ports)

Copper **Straight-Through** between different device types; **Cross-Over** between
same types (the dashed lines).

| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| INTERNET | Gi0/0 / Gi0/1 | ISP-1 / ISP-2 | Gi0/1 | Cross-over |
| ISP-1 / ISP-2 | Gi0/0 | Core-RTR1 / Core-RTR2 | Gi0/0 | Cross-over |
| Core-RTR1 / Core-RTR2 | Gi0/1 | MLS1 / MLS2 | Gi0/1 | Straight |
| MLS1 | Fa0/21–24 | MLS2 | Fa0/21–24 | Cross-over ×4 (Po1) |
| MLS1 / MLS2 | Gi0/2 | Switch4 / Switch5 | Gi0/1 | Cross-over |
| MLS1 | Fa0/1, Fa0/2, Fa0/3 | Br1 / Br2 / BR3 | Gi0/0 | Straight |
| MLS2 | Fa0/1, Fa0/2, Fa0/3 | Br1 / Br2 / BR3 | Gi0/1 | Straight |
| Br1 / Br2 / BR3 | Gi0/2 | Switch1 / 2 / 3 | Gi0/1 | Straight |
| Switch4 | Fa0/1, Fa0/2 | WEB, MAIL | Fa0 | Straight |
| Switch5 | Fa0/1, 0/2, 0/3 | DB, App, Backup | Fa0 | Straight |
| Switch1/2/3 | Fa0/1–2, 0/3–4, 0/5–6 | Staff, ATM, Guest PC+Laptop | Fa0 | Straight |

Branch1 example: PC1+Laptop0 (Staff) → Fa0/1-2, PC2+Laptop1 (ATM) → Fa0/3-4,
PC0+Laptop2 (Guest) → Fa0/5-6. Branch2/3 follow the same pattern.

## Phase order & checkpoints

| Phase | Do | Checkpoint |
|-------|----|-----------|
| 3 | IP plan ([`01-ip-plan-vlsm.md`](01-ip-plan-vlsm.md)) | — |
| 4 | Basic setup on every router/MLS | hostnames, SSH, console set |
| 5 | Internet edge: INTERNET, ISPs, cores (NAT) | `ping 8.8.8.8` on both cores |
| 6 | HQ switching: VTP, VLANs, trunks, Po1, STP | `show etherchannel summary` → Po1(SU); `show vtp status` client revisions match |
| 7 | L3 on MLS (routing, routed ports, SVIs) | MLS1 can ping Core1 `.2` and MLS2 `10.255.0.2` |
| 8 | Branches: router-on-a-stick, DHCP, access switches | Staff PC gets `10.20.0.11`, pings its gateway |
| 9 | Multi-area OSPF | MLS1 `show ip ospf neighbor` → 5 FULL; `O IA 10.20.0.0/24` + `O*E2 0.0.0.0/0` |
| 10 | ACL security | ATM reaches DB/App only; Guest reaches Internet only |
| 11 | Servers static + PCs/laptops DHCP | bindings appear, DNS resolves |
| 12 | Final testing | see [`../verification/test-plan.md`](../verification/test-plan.md) |

## Paste order (Appendix A)

**MLS1 first** (VTP server). Then: INTERNET → ISPs → Core-RTRs → MLS1 → MLS2 →
Switch4/5 → branch routers → branch switches. **Switch4 and Switch5 are two-part**:
paste PART 1, wait until `show vlan brief` lists VLAN 100/200 (learned by VTP),
then paste PART 2.

## Host settings

| Host | IP | Gateway | DNS |
|------|----|---------|-----|
| WEB | `10.10.10.10/24` | `10.10.10.1` | `10.10.10.10` |
| MAIL | `10.10.10.11/24` | `10.10.10.1` | `10.10.10.10` |
| DB / App / Backup | `10.10.30.10–12/24` | `10.10.30.1` | `10.10.10.10` |
| every PC / laptop | **DHCP** | auto | auto |

On WEB server: Services → **DNS On**, add A records `www.bank.com = 10.10.10.10`
and `mail.bank.com = 10.10.10.11`; leave HTTP on. On MAIL: EMAIL domain `bank.com`.

> **Save** with `end` then `write memory` on every device, and `Ctrl+S` the `.pkt`
> often. The first ping in PT often fails while ARP resolves — always ping twice.
