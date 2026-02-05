from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import wfdb


@dataclass
class ExtractedRecord:
    record_id:str
    patient_id: str
    ecg_path: str
    sample_rate: int
    n_leads: int
    length_sec: float
    dominant_symbol: Optional[str]
    arrhythmia_present: Optional[bool]
    label_source: str = "mitdb:atr"


def list_record_ids(mitdb_dir: Path) -> List[str]:
    heas = sorted(mitdb_dir.glob("*.hea"))
    return [p.stem for p in heas]

def compute_record_level_labels(record_id: str, mitdb_dir: Path) -> Tuple[Optional[str], Optional[bool]]:
    try:
        ann = wfdb.rdann(str(mitdb_dir / record_id), "atr")
    except Exception:
        return None, None
    
    symbols = ann.symbol or []
    if not symbols:
        return None, None
    
    counts: Dict[str, int] = {}
    for s in symbols:
        counts[s] = counts.get(s,0) + 1

    dominant_symbol = max(counts.items(), key=lambda kv: kv[1])[0]
    arrhythmia_present = any(s != 'N' for s in symbols)

    return dominant_symbol, arrhythmia_present

def extract_one(record_id: str, mitdb_dir: Path) -> ExtractedRecord:
    record = wfdb.rdrecord(str(mitdb_dir / record_id), physical=False)

    fs = int(record.fs)
    n_leads = int(record.n_sig)
    n_samples = int(record.sig_len)
    length_sec = float(n_samples / fs) if fs > 0 else float("nan")

    dominant_symbol, arrhythmia_present = compute_record_level_labels(record_id, mitdb_dir)

    patient_id = record_id
    ecg_path = str(mitdb_dir / record_id)

    return ExtractedRecord(
        record_id=record_id,
        patient_id=patient_id,
        ecg_path=ecg_path,
        sample_rate=fs,
        n_leads=n_leads,
        length_sec=length_sec,
        dominant_symbol=dominant_symbol,
        arrhythmia_present=arrhythmia_present,
    )


def extract_all(mitdb_dir: Path) -> List[ExtractedRecord]:
    record_ids = list_record_ids(mitdb_dir)
    return [extract_one(rid, mitdb_dir) for rid in record_ids]
