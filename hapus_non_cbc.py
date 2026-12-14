"""Hapus semua data selain Darah Lengkap dari database lama.  Matikan web dulu, lalu: py hapus_non_cbc.py"""
import os
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

from app.seed import REAGEN

db = Path(os.environ.get("SIMRS_DB", Path(__file__).parent / "instance" / "simrs_lab.db"))
if not db.exists():
    raise SystemExit(f"Database tidak ditemukan: {db}")
cadangan = db.with_name(f"{db.stem}.cadangan-{datetime.now():%Y%m%d-%H%M%S}.db")
shutil.copy2(db, cadangan)

conn = sqlite3.connect(db)
conn.execute("PRAGMA foreign_keys=ON")
with conn:  # gagal di tengah = tidak ada yang berubah
    if not conn.execute("SELECT 1 FROM lab_test WHERE kode='HEM-DL'").fetchone():
        raise SystemExit("Pemeriksaan Darah Lengkap (HEM-DL) tidak ditemukan, tidak ada yang dihapus.")
    lain = "SELECT id FROM lab_test WHERE kode!='HEM-DL'"
    order = conn.execute(f"""DELETE FROM lab_order WHERE id NOT IN (SELECT order_id FROM order_test
                             WHERE test_id NOT IN ({lain}))""").rowcount
    conn.execute(f"DELETE FROM order_result WHERE parameter_id IN (SELECT id FROM test_parameter WHERE test_id IN ({lain}))")
    conn.execute(f"DELETE FROM order_test WHERE test_id IN ({lain})")
    tes = conn.execute("DELETE FROM lab_test WHERE kode!='HEM-DL'").rowcount
    conn.execute("DELETE FROM lab_package WHERE id NOT IN (SELECT package_id FROM package_test)")
    nama = [r[0] for r in REAGEN]
    conn.execute(f"DELETE FROM reagent WHERE nama NOT IN ({','.join('?' * len(nama))})", nama)
    conn.execute("DELETE FROM qc_result WHERE analit NOT IN ('Hemoglobin','Leukosit','Trombosit')")
conn.close()
print(f"Selesai: {tes} jenis pemeriksaan dan {order} order non-Darah Lengkap dihapus.")
print("Cadangan sebelum dihapus:", cadangan)
