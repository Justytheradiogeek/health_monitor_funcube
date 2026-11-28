import argparse
import csv
import glob
import os
import re
import subprocess
from datetime import datetime

import matplotlib.pyplot as plt


def decode(audio_file, satellite, f_offset, output_file="result.txt"):
    if os.path.exists(output_file):
        os.remove(output_file)

    subprocess.run([
        "gr_satellites", satellite,
        "--wavfile", audio_file,
        "--f_offset", str(f_offset),
        "--telemetry_output", output_file,
    ])

    if not os.path.exists(output_file):
        return ""

    with open(output_file, encoding="utf-8", errors="replace") as f:
        text = f.read()

    os.remove(output_file)
    return text


def find_value(pattern, text):
    match = re.search(pattern, text)
    if match:
        return match.group(1)
    return None


def parse_filename(audio_file):
    name = os.path.basename(audio_file).replace(".ogg", "")
    parts = name.split("_")
    if len(parts) < 3:
        return None, None
    return parts[1], parts[2]


def collect_rows(input_pattern, satellite, f_offset):
    rows = []
    files = sorted(glob.glob(input_pattern))

    for audio_file in files:
        print("Decoding", audio_file)
        obs_id, time = parse_filename(audio_file)
        if obs_id is None:
            print("File name is not a SatNOGS recording name, skipping")
            continue

        text = decode(audio_file, satellite, f_offset)
        if text.strip() == "":
            print("No packets decoded, skipping")
            continue

        row = {
            "observation_id": obs_id,
            "time": time,
            "batteryvoltage": find_value(r"batteryvoltage\s*=\s*(\d+)", text),
            "rebootcount": find_value(r"rebootcount\s*=\s*(\d+)", text),
            "eclipse": find_value(r"eclipse\s*=\s*(\w+)", text),
            "link": "https://network.satnogs.org/observations/" + obs_id + "/",
        }
        print("  ", row)
        rows.append(row)

    print("Decoded", len(rows), "of", len(files), "recordings")
    return rows


def write_csv(rows, csv_path):
    fieldnames = ["observation_id", "time", "batteryvoltage", "rebootcount", "eclipse", "link"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print("Saved", len(rows), "passes to", csv_path)


def plot_health(csv_path, out_png, satellite, show):
    times = []
    voltages = []
    reboots = []

    with open(csv_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                times.append(datetime.strptime(row["time"], "%Y-%m-%dT%H-%M-%S"))
                voltages.append(int(row["batteryvoltage"]) / 1000)
                reboots.append(int(row["rebootcount"]))
            except (ValueError, TypeError):
                print("   Skipping incomplete row:", row["observation_id"])

    if len(times) == 0:
        print("Nothing to plot")
        return

    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(9, 6))

    ax1.plot(times, voltages, "o")
    ax1.set_ylim(min(voltages) - 0.5, max(voltages) + 0.5)
    ax1.set_ylabel("Battery voltage (V)")
    ax1.set_title(satellite + " health from SatNOGS recordings")
    ax1.grid(True)

    ax2.plot(times, reboots, "o", color="tab:red")
    ax2.set_ylabel("Reboot count")
    ax2.set_xlabel("Time of pass (UTC)")
    ax2.grid(True)

    fig.text(0.01, 0.01, "Data: SatNOGS Network (CC BY-SA 4.0), decoded with gr-satellites",
             fontsize=8, color="gray")

    fig.autofmt_xdate()
    plt.tight_layout(rect=(0, 0.03, 1, 1))
    plt.savefig(out_png)
    print("Chart saved as", out_png)
    if show:
        plt.show()


def main():
    parser = argparse.ArgumentParser(description="Decode SatNOGS recordings and plot satellite health.")
    parser.add_argument("--input", default="*.ogg", help="which recordings to decode (default: *.ogg)")
    parser.add_argument("--satellite", default="FUNcube-1", help="satellite name for gr_satellites")
    parser.add_argument("--f-offset", type=int, default=12000, help="signal position in the audio, in Hz")
    parser.add_argument("--csv", default="results.csv", help="where to save the table")
    parser.add_argument("--out", default="funcube_health.png", help="where to save the chart")
    parser.add_argument("--no-show", action="store_true", help="save the chart without opening a window")
    args = parser.parse_args()

    rows = collect_rows(args.input, args.satellite, args.f_offset)
    write_csv(rows, args.csv)
    plot_health(args.csv, args.out, args.satellite, not args.no_show)


if __name__ == "__main__":
    main()
