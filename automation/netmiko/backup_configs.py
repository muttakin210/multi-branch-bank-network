#!/usr/bin/env python3
"""Back up running-config of every device in inventory.yaml.

Credentials from env: NET_USER, NET_PASS, NET_SECRET (enable).
Writes ./backups/<name>.cfg. For real IOS / CML / GNS3 / EVE-NG (not Packet Tracer).
"""
import os
import pathlib
import sys

import yaml
from netmiko import ConnectHandler

HERE = pathlib.Path(__file__).resolve().parent.parent
OUT = HERE / "backups"


def main():
    user = os.environ.get("NET_USER")
    pw = os.environ.get("NET_PASS")
    secret = os.environ.get("NET_SECRET", "")
    if not user or not pw:
        sys.exit("Set NET_USER and NET_PASS environment variables first.")

    inv = yaml.safe_load((HERE / "inventory.yaml").read_text())
    dtype = inv.get("defaults", {}).get("device_type", "cisco_ios")
    OUT.mkdir(exist_ok=True)

    for dev in inv["devices"]:
        name, host = dev["name"], dev["host"]
        try:
            conn = ConnectHandler(
                device_type=dev.get("device_type", dtype),
                host=host, username=user, password=pw, secret=secret,
            )
            conn.enable()
            cfg = conn.send_command("show running-config")
            (OUT / f"{name}.cfg").write_text(cfg)
            conn.disconnect()
            print(f"[ok]   {name} ({host})")
        except Exception as exc:  # noqa: BLE001
            print(f"[fail] {name} ({host}): {exc}")


if __name__ == "__main__":
    main()
