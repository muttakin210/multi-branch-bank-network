# 01 — IP Plan, VLSM and Subnetting

Three kinds of networks: branch user LANs (VLSM), point-to-point links (`/30`),
and the server networks fixed by the diagram (`/24`).

## VLSM inside each branch /24

Golden rule: allocate the **biggest** subnet first so every subnet starts on a
valid boundary. Each branch gets one `/24`; its three VLANs need different sizes.

| Step | VLAN | Hosts needed | Prefix | Mask | Usable |
|------|------|-------------:|--------|------|-------:|
| 1 | 10 STAFF | 100 | `/25` | 255.255.255.128 | 126 |
| 2 | 30 GUEST | 50 | `/26` | 255.255.255.192 | 62 |
| 3 | 20 ATM | 20 | `/27` | 255.255.255.224 | 30 |
| 4 | spare | — | `/27` | 255.255.255.224 | 30 (future mgmt VLAN) |

### Per-branch allocation

| Branch | VLAN 10 STAFF `/25` | VLAN 30 GUEST `/26` | VLAN 20 ATM `/27` |
|--------|---------------------|---------------------|-------------------|
| Branch1 CTG `10.20.0.0/24` | `10.20.0.0` gw `.1` | `10.20.0.128` gw `.129` | `10.20.0.192` gw `.193` |
| Branch2 SYL `10.30.0.0/24` | `10.30.0.0` gw `.1` | `10.30.0.128` gw `.129` | `10.30.0.192` gw `.193` |
| Branch3 RAJ `10.40.0.0/24` | `10.40.0.0` gw `.1` | `10.40.0.128` gw `.129` | `10.40.0.192` gw `.193` |

> The first 10 addresses of STAFF/GUEST and the first 5 of ATM are excluded from
> DHCP (reserved for printers / static devices).

## Point-to-point links: /30 (from `10.255.0.0/16`)

| Link | Subnet | Side A | Side B |
|------|--------|--------|--------|
| MLS1 ↔ MLS2 (VLAN 250 over Po1) | `10.255.0.0/30` | MLS1 `.1` | MLS2 `.2` |
| MLS1 Fa0/1 ↔ Br1 Gi0/0 | `10.255.1.0/30` | MLS1 `.1` | Br1 `.2` |
| MLS1 Fa0/2 ↔ Br2 Gi0/0 | `10.255.1.4/30` | MLS1 `.5` | Br2 `.6` |
| MLS1 Fa0/3 ↔ BR3 Gi0/0 | `10.255.1.8/30` | MLS1 `.9` | BR3 `.10` |
| MLS2 Fa0/1 ↔ Br1 Gi0/1 | `10.255.2.0/30` | MLS2 `.1` | Br1 `.2` |
| MLS2 Fa0/2 ↔ Br2 Gi0/1 | `10.255.2.4/30` | MLS2 `.5` | Br2 `.6` |
| MLS2 Fa0/3 ↔ BR3 Gi0/1 | `10.255.2.8/30` | MLS2 `.9` | BR3 `.10` |
| MLS1 Gi0/1 ↔ Core-RTR1 | `10.255.3.0/30` | MLS1 `.1` | Core1 `.2` |
| MLS2 Gi0/1 ↔ Core-RTR2 | `10.255.3.4/30` | MLS2 `.5` | Core2 `.6` |
| Core1 Gi0/0 ↔ ISP-1 (public) | `203.0.113.0/30` | Core1 `.1` | ISP-1 `.2` |
| Core2 Gi0/0 ↔ ISP-2 (public) | `198.51.100.0/30` | Core2 `.1` | ISP-2 `.2` |
| ISP-1 ↔ INTERNET | `100.64.1.0/30` | ISP-1 `.1` | INTERNET `.2` |
| ISP-2 ↔ INTERNET | `100.64.2.0/30` | ISP-2 `.1` | INTERNET `.2` |

> **OSPF wildcard trick:** MLS1's three branch links (`.0`, `.4`, `.8`) all fall in
> `10.255.1.0`–`10.255.1.15`, a `/28` (wildcard `0.0.0.15`), so one statement
> `network 10.255.1.0 0.0.0.15 area 0` covers all three.

## Server networks and VLANs

| VLAN | Name | Network | Gateway | Lives on |
|------|------|---------|---------|----------|
| 10 | STAFF | branch `/25` | branch router `.1` | Switch1/2/3 |
| 20 | ATM | branch `/27` | branch router `.193` | Switch1/2/3 |
| 30 | GUEST | branch `/26` | branch router `.129` | Switch1/2/3 |
| 99 | NATIVE | none (unused, security) | — | HQ trunks |
| 100 | SERVERS-DC1 | `10.10.10.0/24` | `10.10.10.1` (MLS1 SVI) | Switch4: WEB .10, MAIL .11 |
| 200 | SERVERS-DC2 | `10.10.30.0/24` | `10.10.30.1` (MLS2 SVI) | Switch5: DB .10, App .11, Backup .12 |
| 250 | CORE-TRANSIT | `10.255.0.0/30` | — | MLS1 ↔ MLS2 OSPF link |
