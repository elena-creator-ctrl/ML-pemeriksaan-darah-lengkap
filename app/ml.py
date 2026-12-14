"""Saran klasifikasi dari data CBC (Decision Tree). Hanya saran, diagnosis ditetapkan dokter.

Pohon disalin dari model final notebook (model_cbc.joblib): DecisionTreeClassifier(max_depth=4,
class_weight="balanced", random_state=42), dilatih pada 80% data/diagnosed_cbc_data_v4.csv setelah
duplikat dibuang. Disalin ke sini supaya aplikasi tidak perlu memasang scikit-learn.
Simpul: (indeks fitur, ambang, cabang <=, cabang >). Daun: nama kelas.
"""
from struct import pack, unpack

# (kode parameter di aplikasi, nama kolom di dataset)
FITUR = [("WBC", "WBC"), ("LYMP", "LYMp"), ("NEUTP", "NEUTp"), ("LYMN", "LYMn"), ("NEUTN", "NEUTn"), ("RBC", "RBC"),
         ("HB", "HGB"), ("HCT", "HCT"), ("MCV", "MCV"), ("MCH", "MCH"), ("MCHC", "MCHC"), ("PLT", "PLT"),
         ("PDW", "PDW"), ("PCT", "PCT")]

KELAS = ['Healthy',
 'Iron deficiency anemia',
 'Leukemia',
 'Leukemia with thrombocytopenia',
 'Macrocytic anemia',
 'Normocytic hypochromic anemia',
 'Normocytic normochromic anemia',
 'Other microcytic anemia',
 'Thrombocytopenia']

POHON = (6,
 12.949999809265137,
 (8,
  100.10000228881836,
  (8,
   79.95000076293945,
   (10, 31.899999618530273, 'Iron deficiency anemia', 'Other microcytic anemia'),
   (10, 31.949999809265137, 'Normocytic hypochromic anemia', 'Normocytic normochromic anemia')),
  'Macrocytic anemia'),
 (11,
  149.5,
  (0,
   10.099999904632568,
   (7, 39.45000076293945, 'Other microcytic anemia', 'Thrombocytopenia'),
   (7, 39.80000114440918, 'Other microcytic anemia', 'Leukemia with thrombocytopenia')),
  (0, 10.050000190734863, (7, 35.20000076293945, 'Iron deficiency anemia', 'Healthy'), 'Leukemia')))


def kelas():
    return list(KELAS)


def _f32(v):
    """scikit-learn membandingkan nilai dalam float32; ditiru agar hasil di sekitar ambang sama."""
    return unpack("f", pack("f", float(v)))[0]


def saran(nilai):
    """nilai: {kode: angka}. None bila 14 parameter CBC belum lengkap."""
    try:
        x = [float(nilai[k]) for k, _ in FITUR]
        x32 = [_f32(v) for v in x]
    except (KeyError, TypeError, ValueError, OverflowError):
        return None
    jalur, node = [], POHON
    while not isinstance(node, str):
        i, batas, kiri, kanan = node
        ya = x32[i] <= batas
        jalur.append({"nama": FITUR[i][1], "nilai": x[i], "op": "≤" if ya else ">", "batas": round(batas, 2)})
        node = kiri if ya else kanan
    return {"label": node, "jalur": jalur}
