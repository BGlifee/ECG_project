from __future__ import annotations

from typing import List, Tuple

import psycopg2
from psycopg2.extras import execute_values

from etl.config import DB
from etl.extract_ecg import ExtractedRecord


def get_conn():
    return psycopg2.connect(
        host=DB.host,
        port=DB.port,
        dbname=DB.dbname,
        user=DB.user,
        password=DB.password,
    )


def upsert_patients(cur, rows: List[Tuple[str, str, int]]):
    sql = """
    INSERT INTO ecg.patients (patient_id, sex, age)
    VALUES %s
    ON CONFLICT (patient_id) DO NOTHING;
    """
    execute_values(cur, sql, rows)


def upsert_records(cur, rows: List[Tuple]):
    sql = """
    INSERT INTO ecg.ecg_records
      (record_id, patient_id, ecg_path, sample_rate, n_leads, length_sec, acquired_time)
    VALUES %s
    ON CONFLICT (record_id) DO UPDATE SET
      patient_id   = EXCLUDED.patient_id,
      ecg_path     = EXCLUDED.ecg_path,
      sample_rate  = EXCLUDED.sample_rate,
      n_leads      = EXCLUDED.n_leads,
      length_sec   = EXCLUDED.length_sec,
      acquired_time= EXCLUDED.acquired_time;
    """
    execute_values(cur, sql, rows)


def upsert_labels(cur, rows: List[Tuple[str, str, str]]):
    sql = """
    INSERT INTO ecg.labels (record_id, label, label_source)
    VALUES %s
    ON CONFLICT (record_id, label) DO NOTHING;
    """
    execute_values(cur, sql, rows)


def load(records: List[ExtractedRecord]):
    with get_conn() as conn:
        with conn.cursor() as cur:
            # patients
            patient_rows = [(r.patient_id, None, None) for r in records]
            upsert_patients(cur, patient_rows)

            # records
            record_rows = [
                (r.record_id, r.patient_id, r.ecg_path, r.sample_rate, r.n_leads, r.length_sec, None)
                for r in records
            ]
            upsert_records(cur, record_rows)

            # labels
            label_rows: List[Tuple[str, str, str]] = []
            for r in records:
                if r.dominant_symbol is not None:
                    label_rows.append((r.record_id, f"dominant_symbol:{r.dominant_symbol}", r.label_source))
                if r.arrhythmia_present is not None:
                    label_rows.append((r.record_id, f"arrhythmia_present:{str(r.arrhythmia_present).lower()}", r.label_source))

            upsert_labels(cur, label_rows)

        conn.commit()
