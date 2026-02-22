#!/usr/bin/env python3
"""
last_to_country.py

Run the `last` command, replace each remote IP with its country name,
and print the enriched output to stdout.

Requirements:
- Python 3.9+
- The `geoip2` package (install via pip)
- A MaxMind GeoLite2 Country database in GeoIP2 format
  (https://dev.maxmind.com/geoip/geolite2-free-geolocation-data)

The script expects the database file to be named `GeoLite2-Country.mmdb`
in the same directory as this script, or you can supply a path via
the environment variable GEOIP_DB.
"""
import os
import subprocess
import sys

try:
    import geoip2.database  # type: ignore
except ImportError:
    print("Missing dependency: install with `pip install geoip2`", file=sys.stderr)
    sys.exit(1)

def get_country(ip: str, reader: geoip2.database.Reader) -> str:
    """Return the country name for an IP address.
    If lookup fails, return the original IP."""
    try:
        response = reader.country(ip)
        # Some addresses may have no ISO code; fall back to the raw IP
        if response.country.iso_code:
            return response.country.name or ip
    except Exception:  # geoip2.errors.AddressNotFoundError etc.
        pass
    return ip

def main() -> None:
    # Locate GeoLite2 database
    db_path = os.getenv("GEOIP_DB", "GeoLite2-Country.mmdb")
    if not os.path.isfile(db_path):
        print(f"GeoIP database not found at {db_path}", file=sys.stderr)
        sys.exit(1)

    reader = geoip2.database.Reader(db_path)

    # Run `last` and capture its output
    try:
        result = subprocess.run(
            ["last", "-a"],  # -a shows hostname/IP at the end of each line
            text=True,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except subprocess.CalledProcessError as exc:
        print(f"Failed to run `last`: {exc.stderr}", file=sys.stderr)
        sys.exit(1)

    for line in result.stdout.splitlines():
        # The IP is usually the last field on the line
        parts = line.rstrip().split()
        if not parts:
            continue

        ip_candidate = parts[-1]
        # Basic check: looks like an IPv4 or IPv6 address
        if any(c.isdigit() for c in ip_candidate) and (
            "." in ip_candidate or ":" in ip_candidate
        ):
            country = get_country(ip_candidate, reader)
            # Replace the IP with the country name (or keep IP if unknown)
            parts[-1] = country

        print(" ".join(parts))

    reader.close()

if __name__ == "__main__":
    main()
