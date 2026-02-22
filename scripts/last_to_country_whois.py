#!/usr/bin/env python3
"""
last_to_country_whois.py

Run the `last` command, replace each remote IP with its country name using the
system's ``whois`` utility. The script parses the country field from the
WHOIS response.

Dependencies:
- Python 3.9+
- The system must have a working ``whois`` binary (common on Linux).

The script does not require any external databases or API keys.
"""
import os
import subprocess
import sys
import re
import shutil

WHOIS_CMD = "whois"  # command to run for WHOIS lookups
COUNTRY_REGEXES = [
    r"\bCountry:\s*(?P<country>.+)",
    r"\bNation:\s*(?P<country>.+)",
    r"\bLocation:\s*(?P<country>.+)",
]


def get_country(ip: str) -> str:
    """Return country name for an IP using the system whois command.
    If lookup fails or country cannot be found, return the original IP."""
    try:
        result = subprocess.run(
            [WHOIS_CMD, ip],
            text=True,
            capture_output=True,
            timeout=10,
        )
        if result.returncode != 0:
            return ip
        output = result.stdout
        for regex in COUNTRY_REGEXES:
            match = re.search(regex, output, re.IGNORECASE)
            if match:
                country = match.group("country").strip()
                # Some responses include extra data after the country; trim at first comma or semicolon
                country = re.split(r"[;,]", country)[0].strip()
                return country
    except Exception:
        pass
    return ip


def main() -> None:
    if not shutil.which(WHOIS_CMD):  # type: ignore[name-defined]
        print("whois command not found. Install the 'whois' package.", file=sys.stderr)
        sys.exit(1)

    try:
        result = subprocess.run(
            ["last", "-a"],
            text=True,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except subprocess.CalledProcessError as exc:
        print(f"Failed to run `last`: {exc.stderr}", file=sys.stderr)
        sys.exit(1)

    for line in result.stdout.splitlines():
        parts = line.rstrip().split()
        if not parts:
            continue
        ip_candidate = parts[-1]
        # Basic IP format check
        if re.match(r"^\d{1,3}(?:\.\d{1,3}){3}$", ip_candidate) or re.match(r"^[0-9a-fA-F:]+$", ip_candidate):
            country = get_country(ip_candidate)
            parts[-1] = country
        print(" ".join(parts))

if __name__ == "__main__":
    main()
