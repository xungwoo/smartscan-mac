#!/usr/bin/env python3
"""SmartScan CLI for macOS - download scanned files from HP MFP scan boxes."""

import argparse
import os
import subprocess
import sys

import toml

from hp_api import HPScanAPI

CONFIG_DIR = os.path.expanduser("~/.smartscan")
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.toml")

DEFAULT_CONFIG = """\
[connection]
ip = "192.168.1.100"
box_name = "MyBox"
# pin = "0000"

[settings]
download_folder = "~/SmartScan"
"""


def ensure_config() -> str:
    """Create default config if it doesn't exist. Returns the config path."""
    if not os.path.exists(CONFIG_PATH):
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(CONFIG_PATH, "w") as f:
            f.write(DEFAULT_CONFIG)
        print(f"Config file created at {CONFIG_PATH}")
        print("Please edit it with your scanner settings:")
        print(f"  smartscan config --edit")
        sys.exit(0)
    return CONFIG_PATH


def load_config() -> dict:
    ensure_config()
    with open(CONFIG_PATH) as f:
        cfg = toml.load(f)
    # Expand ~ in download_folder
    if "settings" in cfg and "download_folder" in cfg["settings"]:
        cfg["settings"]["download_folder"] = os.path.expanduser(
            cfg["settings"]["download_folder"]
        )
    return cfg


def cmd_scan(args):
    """List new documents in the scan box."""
    cfg = load_config()
    conn = cfg["connection"]
    api = HPScanAPI(conn["ip"])

    print(f"Connecting to {conn['ip']}...")
    result = api.read_new_docs(conn["box_name"], conn.get("pin"))

    data = result.get("data", result)
    docs = data.get("documents", [])
    if not docs:
        print("No new documents found.")
        return

    box_name = data.get("boxName", "")
    box_type = data.get("boxType", "")
    print(f"\nBox: {box_name} ({box_type})")
    print(f"Found {len(docs)} document(s):\n")
    for i, doc in enumerate(docs, 1):
        name = doc.get("fileName", "unknown")
        size = doc.get("fileSize", 0)
        scan_date = doc.get("scanDate", "")
        downloaded = doc.get("downloadCount", 0)
        print(f"  {i}. {name}  ({size:,} bytes)  scanned: {scan_date}  downloads: {downloaded}")


def cmd_download(args):
    """Download all new documents from the scan box."""
    cfg = load_config()
    conn = cfg["connection"]
    download_folder = cfg["settings"]["download_folder"]
    api = HPScanAPI(conn["ip"])

    os.makedirs(download_folder, exist_ok=True)

    print(f"Connecting to {conn['ip']}...")
    result = api.read_new_docs(conn["box_name"], conn.get("pin"))

    data = result.get("data", result)
    docs = data.get("documents", [])
    if not docs:
        print("No new documents found.")
        return

    print(f"Found {len(docs)} document(s). Downloading...\n")

    for i, doc in enumerate(docs, 1):
        file_path = doc.get("filePath", "")
        file_name = doc.get("fileName", f"scan_{i}")

        dest = os.path.join(download_folder, file_name)
        # Avoid overwriting
        if os.path.exists(dest):
            base, ext = os.path.splitext(file_name)
            counter = 1
            while os.path.exists(dest):
                dest = os.path.join(download_folder, f"{base}_{counter}{ext}")
                counter += 1

        print(f"  [{i}/{len(docs)}] {file_name}...", end=" ", flush=True)

        try:
            resp = api.download_file(file_path, conn.get("pin"))
            with open(dest, "wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    f.write(chunk)
            size = os.path.getsize(dest)
            print(f"OK ({size:,} bytes)")
        except Exception as e:
            print(f"FAILED ({e})")

    print(f"\nDone. Files saved to: {download_folder}")

    if args.open:
        subprocess.run(["open", download_folder])


def cmd_config(args):
    """Show or edit configuration."""
    if args.edit:
        editor = os.environ.get("EDITOR", "nano")
        ensure_config()
        subprocess.run([editor, CONFIG_PATH])
        return

    cfg = load_config()
    print("Current configuration:\n")
    print(f"  Scanner IP:      {cfg['connection']['ip']}")
    print(f"  Box name:        {cfg['connection']['box_name']}")
    print(f"  PIN:             {'****' if cfg['connection'].get('pin') else '(none)'}")
    print(f"  Download folder: {cfg['settings']['download_folder']}")
    print(f"\n  Config file:     {CONFIG_PATH}")


def main():
    parser = argparse.ArgumentParser(
        description="SmartScan CLI - Download scanned files from HP MFP"
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("scan", help="List new documents in the scan box")

    dl = sub.add_parser("download", help="Download all new documents")
    dl.add_argument("--open", action="store_true", help="Open download folder when done")

    cfg_parser = sub.add_parser("config", help="Show or edit configuration")
    cfg_parser.add_argument("--edit", action="store_true", help="Open config in editor")

    args = parser.parse_args()

    if args.command == "scan":
        cmd_scan(args)
    elif args.command == "download":
        cmd_download(args)
    elif args.command == "config":
        cmd_config(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
