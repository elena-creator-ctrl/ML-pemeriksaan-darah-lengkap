# SIM Laboratorium

Pendataan lab Darah Lengkap (CBC) untuk laboran dengan saran klasifikasi dari machine learning (Decision Tree, 14 parameter CBC).

## Menjalankan (butuh Python 3.9+)

Windows: klik dua kali `jalankan.bat`. Pertama kali butuh internet untuk memasang paket.

Manual:

    python -m pip install -r requirements.txt
    python run.py

Buka http://127.0.0.1:5000 lalu masuk dengan `laboran` / `laboran123`.

## Alur

Data pasien > order > ambil sampel > input CBC > saran AI > dicek laboran > validasi dokter > cetak.

## Catatan

- Saran AI bukan diagnosis. Model dilatih dari `data/diagnosed_cbc_data_v4.csv` (Kaggle: ehababoelnaga/anemia-types-classification).
- Data contoh dan akun demo hanya untuk tugas. Jangan isi data pasien asli.
- Tarik hasil alat (LIS) dan SATUSEHAT hanya simulasi.
- Reset data contoh: `flask --app run init-db`
- Dikembangkan dari SIM-RS Laboratorium (tugas kelompok SIMRS).
