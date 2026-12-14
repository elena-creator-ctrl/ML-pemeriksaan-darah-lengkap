"""Daftar nilai tidak wajar di dataset. Tidak mengubah file.  Jalankan: py cek_dataset.py"""
import csv
from pathlib import Path

# Batas longgar untuk mendeteksi salah ketik/satuan, BUKAN nilai rujukan klinis.
BATAS = {"WBC": (0.1, 500), "LYMp": (0, 100), "NEUTp": (0, 100), "LYMn": (0, 400), "NEUTn": (0, 400),
         "RBC": (0.5, 9), "HGB": (2, 25), "HCT": (8, 70), "MCV": (50, 150), "MCH": (12, 50),
         "MCHC": (20, 40), "PLT": (1, 2000), "PDW": (5, 30), "PCT": (0, 1.5)}

with open(Path(__file__).parent / "data" / "diagnosed_cbc_data_v4.csv", newline="", encoding="utf-8-sig") as f:
    data = list(csv.DictReader(f))

temuan = [(no, k, float(r[k]), r["Diagnosis"]) for no, r in enumerate(data, start=2)  # baris 1 = judul
          for k, (bawah, atas) in BATAS.items() if not bawah <= float(r[k]) <= atas]

print(f"{'Baris':>5}  {'Kolom':<6} {'Nilai':>9}  Diagnosis")
for no, k, v, dx in temuan:
    print(f"{no:>5}  {k:<6} {v:>9g}  {dx}")
print(f"\n{len(temuan)} nilai tidak wajar pada {len({t[0] for t in temuan})} dari {len(data)} baris.")
