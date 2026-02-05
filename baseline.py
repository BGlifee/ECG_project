from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import wfdb
from tqdm import tqdm


def find_record_ids(mitdb_dir: Path) -> list[str]:
    """
    MIT-BIH 폴더에서 record id 목록 찾기.
    보통 100.hea / 100.dat / 100.atr 처럼 존재.
    """
    hea_files = sorted(mitdb_dir.glob("*.hea"))
    record_ids = [f.stem for f in hea_files]

    # sanity: .dat도 있는 것만
    valid = []
    for rid in record_ids:
        if (mitdb_dir / f"{rid}.dat").exists():
            valid.append(rid)
    return valid


def build_metadata(mitdb_dir: Path) -> pd.DataFrame:
    record_ids = find_record_ids(mitdb_dir)
    if not record_ids:
        raise FileNotFoundError(
            f"No .hea/.dat records found in: {mitdb_dir}\n"
            f"Check that this folder contains files like 100.hea, 100.dat, 100.atr"
        )

    rows = []
    for rid in tqdm(record_ids, desc="Reading headers"):
        # header만 읽어도 fs, n_sig, sig_len 얻을 수 있음
        rec = wfdb.rdheader(str(mitdb_dir / rid))
        fs = float(rec.fs)
        n_leads = int(rec.n_sig)
        sig_len = int(rec.sig_len)

        rows.append(
            {
                "record_id": int(rid) if rid.isdigit() else rid,
                "patient_id": int(rid) if rid.isdigit() else rid,  # MIT-BIH는 record=patient로 쓰는 경우가 많음
                "ecg_path": str(mitdb_dir / rid),
                "sample_rate": fs,
                "n_leads": n_leads,
                "length_sec": sig_len / fs if fs else np.nan,
            }
        )

    df = pd.DataFrame(rows).sort_values("record_id").reset_index(drop=True)
    return df


def quick_peek(mitdb_dir: Path, record_id: str) -> None:
    """
    record 하나 실제로 읽어서 shape 확인.
    """
    rec = wfdb.rdrecord(str(mitdb_dir / record_id))
    sig = rec.p_signal if rec.p_signal is not None else rec.d_signal
    print(f"[peek] record={record_id}")
    print(f"  fs={rec.fs}, n_sig={rec.n_sig}, sig_len={rec.sig_len}")
    print(f"  signal shape={sig.shape} (samples, leads)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mitdb_dir",
        type=str,
        required=True,
        help="압축 푼 MIT-BIH 폴더 경로 (예: data/raw/mitdb 또는 .../mit-bih-arrhythmia-database-1.0.0)",
    )
    parser.add_argument(
        "--out_csv",
        type=str,
        default="metadata.csv",
        help="메타데이터 저장 경로",
    )
    parser.add_argument(
        "--peek",
        type=str,
        default=None,
        help="샘플로 확인할 record id (예: 100)",
    )
    args = parser.parse_args()

    mitdb_dir = Path(args.mitdb_dir).expanduser().resolve()
    out_csv = Path(args.out_csv).expanduser().resolve()

    df = build_metadata(mitdb_dir)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_csv, index=False)

    print("\n✅ metadata saved:", out_csv)
    print(df.head(10).to_string(index=False))

    if args.peek:
        quick_peek(mitdb_dir, args.peek)


if __name__ == "__main__":
    main()
