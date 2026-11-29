# Automation (optional)

Inventory-driven config backup/audit with **Netmiko**. Credentials come from
environment variables — never hard-coded.

> **Packet Tracer note:** PT's SSH is not a real device API, so these scripts are
> meant for **real IOS / Cisco CML / GNS3 / EVE-NG**. They are included to show the
> operational layer; they will not drive a PT lab.

```bash
pip install -r requirements.txt
export NET_USER=admin NET_PASS='admin123' NET_SECRET='class'
python netmiko/backup_configs.py        # snapshot every device to ./backups/
```

`inventory.yaml` lists every device and its management IP (loopback/SVI on real gear).
