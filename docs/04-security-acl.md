# 04 — Security: ACLs, Port-security and Hardening

## Segmentation policy (extended named ACLs)

Applied **inbound** on the branch sub-interfaces, as close to the source as
possible. Every ACL ends with a hidden `deny any`.

### ATM VLAN 20 — may reach ONLY the DB and App servers

```
ip access-list extended ATM-POLICY
 permit udp any any eq bootps          ! DHCP
 permit icmp any host 10.20.0.193      ! own gateway
 permit ip any host 10.10.30.10        ! DB server
 permit ip any host 10.10.30.11        ! App server
 deny ip any any                       ! everything else (implicit)
```
Applied: `interface Gi0/2.20 → ip access-group ATM-POLICY in`

### GUEST VLAN 30 — Internet + public website only, no internal network

```
ip access-list extended GUEST-POLICY
 permit udp any any eq bootps
 permit icmp any host 10.20.0.129      ! own gateway
 permit udp any host 10.10.10.10 eq domain   ! DNS
 permit tcp any host 10.10.10.10 eq www      ! company website
 deny ip any 10.0.0.0 0.255.255.255          ! nothing else internal
 permit ip any any                           ! Internet allowed
```
Applied: `interface Gi0/2.30 → ip access-group GUEST-POLICY in`

> On Br2/BR3 use that branch's own gateway addresses (`.193` and `.129` of
> `10.30.0.x` / `10.40.0.x`). **STAFF VLAN 10 has no ACL** — staff reach everything.

## Expected policy outcomes

| From | To | Result |
|------|----|--------|
| Staff PC | DB, WEB, other branches, 8.8.8.8 | ✅ allowed (no ACL) |
| ATM PC | DB `10.10.30.10`, App `10.10.30.11` | ✅ allowed |
| ATM PC | WEB, 8.8.8.8, Staff PC | ⛔ implicit deny |
| Guest PC | 8.8.8.8, `http://www.bank.com` | ✅ Internet + website |
| Guest PC | WEB ping, DB, Staff PC | ⛔ `deny 10.0.0.0/8` |
| Staff PC | Guest PC | ⛔ guest's reply filtered (isolation) |

## Device hardening (every router + multilayer switch)

- `enable secret class`, `service password-encryption`, console password + login.
- `no ip domain-lookup`, MOTD banner.
- **SSHv2 only**: `ip domain-name bank.local`, `username admin secret admin123`,
  `crypto key generate rsa … 1024`, `line vty 0 4 → login local / transport input ssh`.
- Access switches: **port-security** (sticky, max 2, violation restrict), PortFast
  on host ports, and **all unused ports shut down**. Native VLAN 99 is unused.
