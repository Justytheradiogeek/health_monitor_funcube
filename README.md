# FUNcube-1 health monitor

The aim of this project is to automate offline telemetry extraction and health visualization from SatNOGS audio recordings using gr-satellites. For each `.ogg` pass recording, the script runs gr_satellites with a configurable satellite target and frequency offset, parses the decoded telemetry fields, compiles the results into a CSV table, and plots battery voltage (in volts) alongside reboot count over UTC pass timestamps to show spacecraft health trends over time.

![FUNcube-1 health chart](funcube_health.png)


## How to run it

Requirements: [radioconda](https://github.com/ryanvolz/radioconda) (includes GNU Radio and gr-satellites) and matplotlib.

1. Download FUNcube-1 observations with "Good" status from [SatNOGS Network](https://network.satnogs.org/observations/) (audio `.ogg` files) into this folder.
2. In the radioconda prompt, run:

    python funcube_health.py

Run `python funcube_health.py --help` to see all options (input files, satellite, frequency offset, output names).

## Data source and licenses

1. Recordings: [SatNOGS Network](https://network.satnogs.org/), by the Libre Space Foundation and the station operators. The observation used for each row is linked in `results.csv`.
2. `results.csv` and `funcube_health.png` are derived from SatNOGS data and are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
3. The code in this repository is under the MIT License (see `LICENSE`).
4. The recordings themselves are not included here. Each one can be downloaded from its SatNOGS observation page, linked in `results.csv`. All FUNcube-1 observations: [SatNOGS FUNcube-1 observations](https://network.satnogs.org/observations/?sat_id=OTOF-8025-8953-4756-4779).