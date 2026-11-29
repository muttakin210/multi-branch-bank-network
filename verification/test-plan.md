# Verification & Test Plan

> The first ping in Packet Tracer often fails while ARP resolves — **always ping twice.**

## Per-phase checkpoints

| Phase | Command | Expect |
|-------|---------|--------|
| Edge | `ping 8.8.8.8` on Core-RTR1 / Core-RTR2 | success (NAT + default route) |
| Switching | `show etherchannel summary` (MLS) | `Po1(SU)`, Fa0/21–24 `(P)` |
| VTP | `show vtp status` (MLS2/Switch4/Switch5) | domain BANK, mode Client, revision = MLS1 |
| VLANs | `show vlan brief` (Switch5) | VLANs 99/100/200/250 present (never typed there) |
| Trunks | `show interfaces trunk` | Po1 + Gi0/2 trunking, native VLAN 99 |
| STP | `show spanning-tree vlan 100` (MLS1) | "This bridge is the root" |
| L3 | `ping 10.255.3.2` and `ping 10.255.0.2` (MLS1) | success |
| DHCP | `show ip dhcp binding` (branch router) | leases listed; Staff PC `10.20.0.11` |
| OSPF | `show ip ospf neighbor` (MLS1) | 5 neighbours FULL (2.2.2.2, 3.3.3.3, 11/22/33) |
| OSPF | `show ip route ospf` (MLS1) | `O IA 10.20.0.0/24` summary + `O*E2 0.0.0.0/0` |

## Final connectivity / policy matrix

| From | To | Expected | Why |
|------|----|----------|-----|
| Staff PC (any branch) | DB, WEB, other branches, 8.8.8.8 | ✅ Success | no ACL on STAFF |
| ATM PC | DB `10.10.30.10`, App `10.10.30.11` | ✅ Success | allowed by ATM-POLICY |
| ATM PC | WEB, 8.8.8.8, Staff PC | ⛔ Blocked | implicit deny |
| Guest PC | 8.8.8.8; `http://www.bank.com` | ✅ Success | Internet + website allowed |
| Guest PC | ping WEB, DB, Staff PC | ⛔ Blocked | `deny 10.0.0.0/8` |
| Staff PC | Guest PC | ⛔ Blocked | guest's reply filtered (isolation) |

## Redundancy drills

| Action | Test | Expected |
|--------|------|----------|
| Remove ISP-1 ↔ Core-RTR1 cable | PC pings `8.8.8.8` | ✅ fails over to ISP-2 |
| On MLS1: `shutdown` Fa0/1 | Branch1 PC pings DB | ✅ OSPF reroutes via MLS2 |

## Handy show commands

`show ip interface brief` · `show vlan brief` · `show vtp status` ·
`show interfaces trunk` · `show etherchannel summary` · `show spanning-tree` ·
`show ip ospf neighbor` · `show ip route` · `show ip dhcp binding` ·
`show ip nat translations` · `show access-lists` · `show port-security`

## Common fixes

| Problem | Usual cause |
|---------|-------------|
| Trunk won't form on 3560 | add `switchport trunk encapsulation dot1q` first |
| "Native VLAN mismatch" | set `switchport trunk native vlan 99` both ends (incl. Po1) |
| VTP client won't learn VLANs | domain/password/version differ (case-sensitive) or trunk down |
| Po1 shows (SD) / ports (I) | member ports differ, or one side not `mode active` |
| PC gets `169.254.x.x` | wrong access VLAN, missing VLAN, trunk not allowed, sub-int encap, or missing `no shutdown` on Gi0/2 |
| OSPF neighbour missing | wrong network/wildcard, interface down, area mismatch, passive by mistake |
| Reach servers but not 8.8.8.8 | check NAT inside/outside, `default-information originate`, `O*E2 0.0.0.0/0` |
| SVI down/down | VLAN not on that switch yet (VTP), or no up port in that VLAN |
