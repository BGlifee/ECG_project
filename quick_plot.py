import argparse
from pathlib import Path

import wfdb
import matplotlib.pyplot as plt


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mitdb_dir", type=str, required=True, help="Folder that contains records like 100.hea/100.dat")
    p.add_argument("--record", type=str, default="100", help="Record id, e.g., 100, 101, 102...")
    p.add_argument("--start_sec", type=float, default=0.0, help="Start time in seconds")
    p.add_argument("--duration_sec", type=float, default=10.0, help="Duration to plot in seconds")
    args = p.parse_args()

    mitdb_dir = Path(args.mitdb_dir)
    rec_path = mitdb_dir / args.record

    # Read header to get sampling rate
    header = wfdb.rdheader(str(rec_path))
    fs = float(header.fs)

    start = int(args.start_sec * fs)
    n_samples = int(args.duration_sec * fs)

    # Read only a slice for speed
    record = wfdb.rdrecord(str(rec_path), sampfrom=start, sampto=start + n_samples)
    sig = record.p_signal  # shape: (samples, leads)
    lead_names = record.sig_name

    t = [(start + i) / fs for i in range(sig.shape[0])]


    # Plot: one subplot per lead
    n_leads = sig.shape[1]
    fig, axes = plt.subplots(n_leads, 1, sharex=True, figsize=(12, 2.5 * n_leads))
    if n_leads == 1:
        axes = [axes]

    for i, ax in enumerate(axes):
        ax.plot(t, sig[:, i], linewidth=1)
        ax.set_ylabel(lead_names[i] if lead_names else f"Lead {i+1}")
        ax.grid(True, alpha=0.3)

    axes[-1].set_xlabel("Time (sec)")
    fig.suptitle(f"MIT-BIH record {args.record} | {args.start_sec:.2f}s–{args.start_sec+args.duration_sec:.2f}s | fs={fs:g}Hz")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
