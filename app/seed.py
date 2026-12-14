"""Data contoh: katalog, pasien, dokter, order 14 hari + antrian hari ini (mengikuti desain)."""
import random
from datetime import date, datetime, timedelta

from werkzeug.security import generate_password_hash

from . import ml
from .catalog import import_master
from .services import (PRIORITAS, eval_formula, evaluate, fmt_lab, int_to_rm, log_status, ref_text, tarif_for)

PAKET = []
# 8 pasien desain: rm, nama, nik, tgl lahir, jk, hp, alamat, penjamin
DESAIN = [
    ("00-12-01", "Aisyah Putri", "3273015405950002", "1995-04-12", "P", "0812-3456-7890", "Jl. Merdeka No. 12", "BPJS"),
    ("00-12-02", "Hendra Wijaya", "3273022007840003", "1984-07-20", "L", "0815-2211-3344", "Jl. Asia Afrika No. 3", "Umum"),
    ("00-12-03", "Dewi Lestari", "3273026108890004", "1989-08-21", "P", "0813-9988-7766", "Jl. Ahmad Yani No. 45", "Umum"),
    ("00-12-04", "Siti Aminah", "3273035405880001", "1988-05-14", "P", "0811-2233-4455", "Jl. Diponegoro No. 8", "Asuransi"),
    ("00-12-05", "Budi Hartono", "3273051003700009", "1970-03-10", "L", "0857-6655-4433", "Jl. Sudirman No. 102", "BPJS"),
    ("00-12-06", "Rizky Ramadhan", "3273061209990005", "1999-09-12", "L", "0819-1122-3344", "Jl. Pahlawan No. 21", "Umum"),
    ("00-12-07", "Ahmad Fauzi", "3273070502810006", "1981-02-05", "L", "0821-7788-9900", "Jl. Cendana No. 7", "Umum"),
    ("00-12-08", "Rina Marlina", "3273084406920007", "1992-06-04", "P", "0822-3344-5566", "Jl. Kenanga No. 15", "BPJS"),
]
LAIN = ["Siti Rahmawati", "Agus Prasetyo", "Ratna Sari", "Eko Nugroho", "Nur Aini", "Fajar Ramadhan", "Wulandari",
        "Yusuf Hidayat", "Putri Maharani", "Bambang Sutrisno", "Lilis Suryani", "Dimas Anggara", "Maya Kusumawati",
        "Teguh Santosa", "Sri Wahyuni", "Andika Putra", "Indah Permata", "Rudi Hermawan", "Kartika Dewi",
        "Samsul Arifin", "Fitriani", "Galih Saputra", "Tri Handayani", "Joko Kurniawan", "Mega Puspita"]
ALAMAT = ["Keputih, Surabaya", "Gubeng, Surabaya", "Rungkut, Surabaya", "Sukolilo, Surabaya", "Wonokromo, Surabaya",
          "Tegalsari, Surabaya", "Waru, Sidoarjo", "Gresik Kota"]
DOKTER = [
    ("dr. Andi Pratama, Sp.PD", "Penyakit Dalam", "Poli Penyakit Dalam"), ("dr. Siti Rahma, Sp.A", "Anak", "Poli Anak"),
    ("dr. Budi Santoso", "Umum", "IGD / Poli Umum"), ("dr. Rahmat Hidayat, Sp.JP", "Jantung", "Poli Jantung"),
    ("dr. Linda Kartika, Sp.OG", "Kandungan", "Poli Kandungan"),
]
REAGEN = [
    ("Diluent Sysmex (20L)", "jerigen", 2, 5, "Stok menipis"),
    ("Lyse Reagent Hematologi", "botol", 14, 6, None),
    ("Cleaning Solution Hematologi", "botol", 8, 4, None),
    ("Kontrol Darah 3 Level", "vial", 12, 6, None),
    ("Tabung EDTA 3 mL Vacutainer", "pcs", 420, 200, "Kalibrasi Alat: 01/12/2026"),
]


def _gen_value(p, jk, rng, abnormal):
    if p["tipe"] == "pilihan":
        opts = p["pilihan"].split("|")
        return rng.choice([o for o in opts if o != p["nilai_normal"]]) if abnormal else p["nilai_normal"]
    lo, hi = (p["ref_min_p"], p["ref_max_p"]) if jk == "P" else (p["ref_min_l"], p["ref_max_l"])
    lo_ = lo if lo is not None else hi * 0.5
    hi_ = hi if hi is not None else lo * 1.6
    span = hi_ - lo_
    if abnormal:
        up = lo is None or (hi is not None and rng.random() < 0.7)
        v = hi_ + span * rng.uniform(0.05, 0.5) if up else lo_ - span * rng.uniform(0.05, 0.4)
    else:
        v = rng.uniform(lo_ + span * 0.1, hi_ - span * 0.1)
    return fmt_lab(max(v, 0), p["desimal"])


def seed_all(conn):
    rng = random.Random(2026)
    today = date.today()
    now = datetime.now()

    # ---- pengguna -------------------------------------------------------------
    lab = conn.execute("INSERT INTO user(username,password_hash,nama,role) VALUES (?,?,?,'admin')",
                       ("laboran", generate_password_hash("laboran123"), "Laboran")).lastrowid
    uid = {"kasir": lab, "analis": lab, "patologi": lab}
    analis_ids = [lab]

    for nama, sp, unit in DOKTER:
        conn.execute("INSERT INTO doctor(nama,spesialis,unit_asal) VALUES (?,?,?)", (nama, sp, unit))
    doc_ids = [r["id"] for r in conn.execute("SELECT id FROM doctor ORDER BY id")]

    # ---- katalog pemeriksaan: sumber tunggal dataset_master_lab.csv -----------------
    import_master(conn)
    tests = {r["kode"]: r for r in conn.execute("SELECT * FROM lab_test")}
    params = {}
    for r in conn.execute("SELECT * FROM test_parameter ORDER BY test_id, urutan"):
        params.setdefault(r["test_id"], []).append(r)
    for nama, desk, kodes in PAKET:
        pid = conn.execute("INSERT INTO lab_package(nama,deskripsi) VALUES (?,?)", (nama, desk)).lastrowid
        for k in kodes:
            conn.execute("INSERT INTO package_test VALUES (?,?)", (pid, tests[k]["id"]))

    # ---- pasien -----------------------------------------------------------------
    for rm, nama, nik, lahir, jk, hp, alamat, pj in DESAIN:
        conn.execute("INSERT INTO patient(no_rm,nik,nama,jenis_kelamin,tgl_lahir,no_hp,alamat,penjamin) VALUES (?,?,?,?,?,?,?,?)",
                     (rm, nik, nama, jk, lahir, hp, alamat, pj))
    for i, nama in enumerate(LAIN):
        jk = "P" if i % 2 == 0 else "L"
        lahir = today - timedelta(days=rng.randint(20, 70) * 365 + rng.randint(0, 364))
        conn.execute("INSERT INTO patient(no_rm,nik,nama,jenis_kelamin,tgl_lahir,no_hp,alamat,penjamin) VALUES (?,?,?,?,?,?,?,?)",
                     (int_to_rm(1209 + i), "3578" + "".join(str(rng.randint(0, 9)) for _ in range(12)), nama, jk,
                      lahir.isoformat(), "0812" + "".join(str(rng.randint(0, 9)) for _ in range(8)), rng.choice(ALAMAT),
                      rng.choice(["BPJS", "BPJS", "Umum", "Asuransi"])))
    # pasien pada slide kuliah tamu
    conn.execute("INSERT INTO patient(no_rm,nik,nama,jenis_kelamin,tgl_lahir,no_hp,alamat,penjamin) VALUES (?,?,?,?,?,?,?,?)",
                 ("00-12-34", "3578071505810010", "Budi S.", "L", "1981-05-15", "0812-0000-1234", "Keputih, Surabaya", "Umum"))
    patients = {r["id"]: r for r in conn.execute("SELECT * FROM patient")}
    by_rm = {r["no_rm"]: r for r in patients.values()}

    counters = {}  # (hari, prefix) -> n ; (hari,'all') -> n

    def make_order(day, pt, kodes, status, dt, prioritas="rutin", asal="Rawat Jalan", unit="Poli Penyakit Dalam",
                   diag=None, catatan=None, fixed=None, pay=None, reject_first=False, dokter=None, kritis=False):
        """Buat satu order lengkap hingga `status`. pay: None/'full'/('dp', nominal)/'none'."""
        counters[(day, "all")] = counters.get((day, "all"), 0) + 1
        px = PRIORITAS[prioritas]["prefix"]
        counters[(day, px)] = counters.get((day, px), 0) + 1
        no_order = f"LAB-{day:%Y%m%d}-{counters[(day, 'all')]:03d}"
        kode_antrian = f"{px}-{counters[(day, px)]:02d}"
        t = lambda m: (dt + timedelta(minutes=m)).strftime("%Y-%m-%d %H:%M")
        oid = conn.execute(
            """INSERT INTO lab_order(no_order,kode_antrian,patient_id,doctor_id,asal,unit_asal,prioritas,persiapan,diagnosa,
               catatan_klinis,status,tgl_order) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
            (no_order, kode_antrian, pt["id"], dokter or rng.choice(doc_ids), asal, unit, prioritas,
             "Non-Puasa", diag, catatan, "menunggu",
             t(0))).lastrowid
        log_status(conn, oid, "menunggu", None, "Order masuk dari dokter", t(0))
        subtotal = 0
        for k in kodes:
            tarif = tarif_for(tests[k], pt["penjamin"])
            subtotal += tarif
            conn.execute("INSERT INTO order_test(order_id,test_id,tarif) VALUES (?,?,?)", (oid, tests[k]["id"], tarif))

        steps = ["menunggu", "dipanggil", "sampel_diambil", "diperiksa", "validasi1", "selesai"]
        reach = steps.index(status)
        analis = rng.choice(analis_ids)
        if reach >= 1:
            wp = dt + timedelta(minutes=8) if status != "dipanggil" else min(now - timedelta(minutes=3), dt + timedelta(minutes=30))
            conn.execute("UPDATE lab_order SET status='dipanggil', waktu_panggil=?, jumlah_panggil=1 WHERE id=?",
                         (wp.strftime("%Y-%m-%d %H:%M"), oid))
            log_status(conn, oid, "dipanggil", analis, "Pasien dipanggil ke lab", wp.strftime("%Y-%m-%d %H:%M"))
        if reach >= 2:
            tubes = {}
            for k in kodes:
                tubes.setdefault(tests[k]["tabung"], []).append(tests[k]["jenis_sampel"])
            letters = iter("ABCDEFGH")
            for tab, smp in tubes.items():
                vol = float("".join(c for c in tab.split()[-2] if c.isdigit() or c == ".") or 3)
                stt = "diproses" if reach >= 3 else "diterima"
                if reject_first and tab.startswith("EDTA"):
                    conn.execute("""INSERT INTO specimen(order_id,kode,tabung,jenis_sampel,volume_ml,status,alasan_tolak,petugas_id,waktu)
                                    VALUES (?,?,?,?,?,'ditolak','Hemolisis',?,?)""",
                                 (oid, f"SMP-{day:%Y%m%d}-{no_order[-3:]}-{next(letters)}", tab, smp[0], vol, analis, t(14)))
                conn.execute("""INSERT INTO specimen(order_id,kode,tabung,jenis_sampel,volume_ml,status,petugas_id,waktu)
                                VALUES (?,?,?,?,?,?,?,?)""",
                             (oid, f"SMP-{day:%Y%m%d}-{no_order[-3:]}-{next(letters)}", tab, smp[0], vol, stt, analis, t(18)))
            conn.execute("UPDATE lab_order SET status='sampel_diambil' WHERE id=?", (oid,))
            log_status(conn, oid, "sampel_diambil", analis, "Sampel diambil & diberi barcode", t(18))
        crit = False
        if reach >= 3:
            vals = {}
            for k in kodes:
                for p in params[tests[k]["id"]]:
                    if p["rumus"]:
                        continue
                    if fixed and p["kode"] in fixed:
                        v = fixed[p["kode"]]
                    else:
                        v = _gen_value(p, pt["jenis_kelamin"], rng, rng.random() < 0.06)
                    flag, v = evaluate(p, v, pt["jenis_kelamin"])
                    crit = crit or flag in ("HH", "LL")
                    vals[(k, p["kode"])] = float(v) if p["tipe"] == "angka" else None
                    conn.execute("""INSERT INTO order_result(order_id,parameter_id,nilai,flag,rujukan_teks,sumber)
                                    VALUES (?,?,?,?,?,?)""",
                                 (oid, p["id"], v, flag, ref_text(p, pt["jenis_kelamin"]), rng.choice(["alat", "alat", "manual"])))
                for p in params[tests[k]["id"]]:
                    if p["rumus"]:
                        kv = {c: x for (kk, c), x in vals.items() if kk == k and x is not None}
                        v = fmt_lab(eval_formula(p["rumus"], kv), p["desimal"])
                        flag, v = evaluate(p, v, pt["jenis_kelamin"])
                        conn.execute("""INSERT INTO order_result(order_id,parameter_id,nilai,flag,rujukan_teks,sumber)
                                        VALUES (?,?,?,?,?,'rumus')""", (oid, p["id"], v, flag, ref_text(p, pt["jenis_kelamin"])))
            conn.execute("UPDATE lab_order SET status='diperiksa', waktu_hasil=?, petugas_hasil=?, versi=0 WHERE id=?",
                         (t(35), analis, oid))
            log_status(conn, oid, "diperiksa", analis, "Hasil diinput / ditarik dari alat", t(35))
        if reach >= 4:
            conn.execute("UPDATE lab_order SET status='validasi1', validator1_id=?, waktu_validasi1=? WHERE id=?",
                         (analis, t(38), oid))
            log_status(conn, oid, "validasi1", analis, "Dicek laboran", t(38))
            if crit:
                conn.execute("UPDATE lab_order SET kritis_lapor_at=?, kritis_lapor_ke=? WHERE id=?",
                             (t(42), "dr. jaga IGD", oid))
        if reach >= 5:
            tat = rng.randint(30, 58)
            conn.execute("UPDATE lab_order SET status='selesai', validator2_id=?, waktu_validasi2=? WHERE id=?",
                         (uid["patologi"], t(tat), oid))
            from .routes.results import DOKTER_PK
            hasil = {r["kode"]: r["nilai"] for r in conn.execute(
                """SELECT p.kode, r.nilai FROM order_result r JOIN test_parameter p ON p.id=r.parameter_id
                   JOIN lab_test t ON t.id=p.test_id WHERE r.order_id=? AND t.kode='HEM-DL'""", (oid,))}
            ai = ml.saran(hasil)
            conn.execute("UPDATE lab_order SET validator_dokter=?, dx_dokter=? WHERE id=?", (DOKTER_PK, ai and ai["label"], oid))
            log_status(conn, oid, "selesai", uid["patologi"], f"Divalidasi {DOKTER_PK}", t(tat))
        return oid

    paket = [["HEM-DL"]]
    diags = ["D64.9 — Anemia, tidak spesifik", "R53 — Lemas dan mudah lelah", "R50.9 — Demam, tidak spesifik",
             "Z00.0 — Pemeriksaan kesehatan umum", "Z01.8 — Pemeriksaan pra-operasi", None]
    units = ["Poli Penyakit Dalam", "Poli Anak", "Poli Umum", "Poli Jantung"]
    pids = [p for p in patients if patients[p]["no_rm"] not in ("00-12-05",)]
    budi_h = by_rm["00-12-05"]

    # 14 hari ke belakang: selesai
    for back in range(14, 0, -1):
        day = today - timedelta(days=back)
        for i in range(rng.randint(5, 10)):
            pt = patients[rng.choice(pids)]
            dt = datetime.combine(day, datetime.min.time()) + timedelta(hours=7 + i // 2, minutes=rng.randint(0, 59))
            pr = rng.choices(["rutin", "cito", "stat"], [8, 1.2, 0.8])[0]
            make_order(day, pt, rng.choice(paket), "selesai", dt, prioritas=pr,
                       asal="IGD" if pr == "stat" else rng.choice(["Rawat Jalan"] * 3 + ["Rawat Inap"]),
                       unit="Instalasi Gawat Darurat" if pr == "stat" else rng.choice(units),
                       diag=rng.choice(diags), reject_first=rng.random() < 0.06)
    # Riwayat Budi Hartono (untuk delta check) & Budi S. pada slide kuliah tamu
    d7 = today - timedelta(days=7)
    make_order(d7, budi_h, ["HEM-DL"], "selesai", datetime.combine(d7, datetime.min.time()) + timedelta(hours=8, minutes=10),
               fixed={"HB": "11.4", "HCT": "36.0", "WBC": "9.2", "PLT": "230", "RBC": "4.10"},
               diag="D64.9 — Anemia, tidak spesifik", pay="full", dokter=doc_ids[0])
    d1 = today - timedelta(days=1)
    make_order(d1, by_rm["00-12-34"], ["HEM-DL"], "selesai", datetime.combine(d1, datetime.min.time()) + timedelta(hours=8, minutes=40),
               fixed={"HB": "13.5", "HCT": "41.0", "WBC": "7.8", "PLT": "250", "RBC": "4.80"},
               diag="D64.9 — Anemia, tidak spesifik", catatan="Kontrol rutin", pay="full", dokter=doc_ids[0])

    # ---- Antrian hari ini: mengikuti desain (8 order) --------------------------------
    def at(mins_ago):
        d = now - timedelta(minutes=mins_ago)
        return d if d.date() == today else datetime.combine(today, datetime.min.time()) + timedelta(minutes=5)
    plan = [
        ("00-12-01", ["HEM-DL"], "selesai", at(150), "rutin", "Rawat Jalan", "Poli Penyakit Dalam", "Z00.0 — Pemeriksaan kesehatan umum", None, "full"),
        ("00-12-02", ["HEM-DL"], "selesai", at(130), "rutin", "Rawat Jalan", "Poli Umum", "R50.9 — Demam, tidak spesifik", None, ("full", "QRIS")),
        ("00-12-03", ["HEM-DL"], "selesai", at(115), "rutin", "Rawat Jalan", "Poli Penyakit Dalam", "D64.9 — Anemia, tidak spesifik", None, ("full", "Tunai")),
        ("00-12-04", ["HEM-DL"], "diperiksa", at(70), "cito", "Rawat Inap", "Ruang Melati", "D64.9 — Anemia, tidak spesifik", None, ("dp", 50000)),
        ("00-12-05", ["HEM-DL"], "validasi1", at(60), "stat", "IGD", "Instalasi Gawat Darurat", "D64.9 — Anemia, tidak spesifik",
         {"HB": "6.8", "HCT": "22.0", "WBC": "14.8", "PLT": "210", "RBC": "3.10"}, "none"),
        ("00-12-06", ["HEM-DL"], "dipanggil", at(25), "rutin", "Rawat Jalan", "Poli Penyakit Dalam", "D64.9 — Anemia, tidak spesifik", None, "none"),
        ("00-12-07", ["HEM-DL"], "menunggu", at(15), "rutin", "Rawat Jalan", "Poli Umum", "D64.9 — Anemia, tidak spesifik", None, "none"),
        ("00-12-08", ["HEM-DL"], "menunggu", at(8), "cito", "Rawat Jalan", "Poli Kandungan", "D64.9 — Anemia, tidak spesifik", None, "none"),
    ]
    for rm, kodes, st, dt, pr, asal, unit, diag, fixed, pay in plan:
        make_order(today, by_rm[rm], kodes, st, dt, prioritas=pr, asal=asal, unit=unit, diag=diag, fixed=fixed, pay=pay,
                   reject_first=(rm == "00-12-04"), dokter=doc_ids[2] if asal == "IGD" else None)
    # pembayaran hasil seed yang 'full' pada order hari ini selesai mengikuti metode penjamin
    # (Aisyah -> Klaim BPJS) sudah ditangani oleh pay="full".

    # ---- inventaris & QC ---------------------------------------------------------------
    for nama, sat, stok, mn, cat in REAGEN:
        conn.execute("INSERT INTO reagent(nama,satuan,stok,stok_min,catatan) VALUES (?,?,?,?,?)", (nama, sat, stok, mn, cat))
    for analit, mean, sd in [("Hemoglobin", 13.0, 0.25), ("Leukosit", 7.5, 0.2), ("Trombosit", 250.0, 6.0)]:
        for back in range(19, -1, -1):
            conn.execute("INSERT INTO qc_result(tanggal,analit,nilai,mean,sd,user_id) VALUES (?,?,?,?,?,?)",
                         ((today - timedelta(days=back)).isoformat(), analit,
                          round(rng.gauss(mean, sd * 0.7), 2), mean, sd, uid["analis"]))
