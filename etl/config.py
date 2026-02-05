from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class DBConfig:
    host: str = "localhost"
    port: int = 5432
    dbname: str = "labor_db"
    user: str = "admin"
    password: str = "admin"

@dataclass(frozen=True)
class Paths:
    mitdb_dir: Path = Path(r"C:\ecg_data\ecg_project\data\raw\mit-bih-arrhythmia-database-1.0.0")

DB = DBConfig()
PATHS = Paths()
