# last_to_country_whois.py

This Python script augments the output of the Linux `last` command by replacing each remote IP address with its country name, using the system's `whois` utility for lookup.

## Prerequisites
- **Python 3.9+**
- A working `whois` binary (most Linux distributions provide it via the `whois` package).

## Usage
```bash
# Make sure the script is executable
chmod +x scripts/last_to_country_whois.py

# Run it directly
scripts/last_to_country_whois.py
```
The output will mirror `last -a` but with the last field (IP) replaced by the country name when available.

## How It Works
1. Executes `last -a` to get login records.
2. For each line, extracts the final token which is expected to be an IP address.
3. Calls `whois <ip>` and parses common fields (`Country:`, `Nation:`, `Location:`) to find a country name.
4. Prints the modified line.

If `whois` cannot determine a country, the original IP remains unchanged.

## Limitations
- The script relies on free WHOIS lookups; rate limits may apply.
- Parsing is heuristic and may fail for non‑standard WHOIS outputs.
- IPv6 support depends on the underlying WHOIS server providing location data.

---
