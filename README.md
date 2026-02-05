# ECG Arrhythmia Detection with SQL + Time-Series ETL

End-to-end healthcare data pipeline for ECG arrhythmia detection using:

- PostgreSQL for cohort definition
- Python ETL for ECG ingestion
- MIT-BIH Arrhythmia Dataset
- Baseline machine learning classifier

This project demonstrates a real-world workflow:

ECG files → Python ETL → SQL cohort → ML baseline.

---

## 📌 Project Overview

Electrocardiograms (ECGs) are often stored as raw waveform files, while patient metadata and labels live in relational databases.

This project builds a minimal but realistic pipeline:

1. Extract ECG signals from MIT-BIH
2. Load metadata into PostgreSQL
3. Create SQL cohorts
4. Train a baseline arrhythmia classifier

Goal: show how clinical time-series + SQL + ML connect in practice.

---

## 🗂 Dataset

MIT-BIH Arrhythmia Database (PhysioNet)

Each record:
- 2 ECG leads
- 360 Hz sampling
- ~30 minutes duration

---

## 🧱 Architecture