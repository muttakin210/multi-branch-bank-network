# 02 — VLANs, VTP, Trunking, EtherChannel and STP

## VTP (VLAN Trunking Protocol)

VLANs are created **once** on MLS1 and copied to the other HQ switches over trunks.
Branch switches are **transparent** because a router sits between each branch and
HQ, so VTP updates can never reach them — each branch keeps its own VLANs.

| VTP mode | Create VLANs? | Learns from server? | Used on |
|----------|---------------|---------------------|---------|
| Server | Yes | sends updates | MLS1 |
| Client | No | Yes | MLS2, Switch4, Switch5 |
| Transparent | Yes (local only) | No (passes through) | Switch1/2/3 (branches) |

Domain `BANK`, password `vtp123`, version 2 — must match **exactly** (case-sensitive).
Set the version **before** switching a client to client mode.

## Trunks (802.1Q)

- All HQ trunks use **native VLAN 99** (an unused VLAN) to blunt VLAN-hopping. It
  must match on both ends, including the Port-channel.
- The 3560 needs `switchport trunk encapsulation dot1q` before `switchport mode trunk`;
  the 2960 does not.
- Branch trunks allow only `vlan 10,20,30`.

## EtherChannel (LACP) — MLS1 ↔ MLS2

Four cables (Fa0/21–24) are bundled into **Port-channel1** with `channel-group 1
mode active` (LACP). Without it, STP would block 3 of the 4 links; with it they
become one logical trunk at 4× bandwidth. (If you only cabled 3, use Fa0/22–24.)

## STP (Rapid-PVST+)

One fast spanning tree per VLAN; root placement follows the data centres:

| | VLAN 1, 99, 100, 250 | VLAN 200 |
|--|----------------------|----------|
| **MLS1** | root **primary** | root secondary |
| **MLS2** | root secondary | root **primary** |

So DC1 (VLAN 100) traffic prefers MLS1 and DC2 (VLAN 200) prefers MLS2, each on
its shortest path. End-device ports use **PortFast**; branch access ports also add
**port-security** (sticky, max 2, violation restrict).
