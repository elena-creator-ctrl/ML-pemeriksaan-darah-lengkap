# HemaCheck: cara pasang

Data pasien asli butuh izin institusi dan pemenuhan UU Perlindungan Data Pribadi. Untuk penelitian atau uji coba, pakai data pasien fiktif.

## A. Satu komputer (tanpa server)
1. Ekstrak zip, buka `index.html` di Chrome atau Edge. Atau upload ke GitHub Pages (Add file > Upload files, lalu Settings > Pages > main, / (root)).
2. Di halaman login, klik salah satu peran (Admin, Petugas pendaftaran, ATLM, Dokter Sp.PK, Auditor mutu) untuk mengisi email dan kata sandi otomatis, lalu klik Masuk. Email berbentuk `peran@hemacheck.id` (admin, pendaftaran, atlm, sppk, auditor), kata sandi `hema1234`.
3. Admin bisa menambah dan menghapus akun di menu **Kelola akun**.
4. Data tersimpan di browser yang dipakai, bukan dibagi antar komputer, dan bukan pengaman setara server. Untuk pemakaian bersama, pakai bagian B.

## B. Akun asli dan data bersama dengan Supabase
1. Buat project di supabase.com.
2. **SQL Editor**: tempel seluruh isi `supabase/schema.sql`, klik **Run**.
   Kalau kamu sudah pernah menjalankan schema versi lama dan belum ada data penting, jalankan dulu `drop table if exists public.city_data, public.exams, public.audit, public.profiles cascade;` lalu schema baru, lalu ulangi langkah 5.
3. **Authentication**: matikan pendaftaran mandiri (*Allow new users to sign up*).
4. **Authentication > Users > Add user**: buat akun admin pertama (centang *Auto Confirm*).
5. Di SQL Editor, ganti email dan nama lalu jalankan:
   ```sql
   insert into public.profiles(id,nama,email,role)
   select id,'Nama Admin',email,'admin' from auth.users where email='emailmu@contoh.com';
   ```
6. **Edge Functions**: buat fungsi `kelola-akun`, tempel isi `supabase/kelola-akun.ts`, **Deploy**.
7. **Project Settings > API**: salin Project URL dan kunci **anon / publishable** ke `config.js`. Isi juga nama lab.
   Jangan pernah menaruh kunci **service_role** di `config.js` atau GitHub.
8. Upload ulang `config.js`. Masuk sebagai admin, lalu buat akun lain dari menu **Kelola akun**.

## Alur kerja
Petugas pendaftaran mendaftarkan pasien (kota tempat tinggal wajib diisi untuk fitur penyakit per kota) > ATLM mengisi nilai, melampirkan foto, dan memverifikasi > dokter Sp.PK mencentang diagnosis, menulis kesan, lalu memvalidasi atau mengembalikan > hasil dicetak atau diekspor. Hasil yang sudah divalidasi terkunci.
Hanya ATLM yang bisa mengisi nilai, dan hanya dokter yang bisa mengisi diagnosis. Peran lain hanya melihat. Admin mengelola akun. Auditor hanya membaca.

## Data penyakit per kota
Saat dokter mencentang diagnosis (anemia, leukemia dugaan, trombositopenia, leukositosis, leukopenia, polisitemia), halaman pemeriksaan menampilkan grafik dan regresi linear penyakit itu di kota pasien.
Datanya dimasukkan dokter atau admin di menu **Data penyakit**, satu per satu atau lewat CSV dengan kolom `kota, penyakit, kelompok, tahun, nilai, sumber`. Regresi baru dihitung dari 3 tahun data. Untuk anemia, `kelompok` diisi np, pr, u5, m, atau sc; untuk penyakit lain boleh dikosongkan.
Anemia memakai prevalensi (%). Penyakit lain memakai kasus tercatat per 100.000 penduduk per tahun.

## Perlu dicek sebelum dipakai sungguhan
- Format laporan disusun dari susunan yang lazim, bukan formulir nasional resmi. Cocokkan dengan formulir lab atau RS.
- Tanda tangan di laporan adalah nama akun, bukan tanda tangan elektronik tersertifikasi.
- Model belum diuji klinis. Diagnosis tetap tanggung jawab dokter.
- Foto hanya disimpan sebagai lampiran, angkanya belum dibaca otomatis.
- Impor CSV pemeriksaan: kolom wajib `no` dan `HGB`; lainnya `pasien`, `rm`, `sex` (L/P), dan nama parameter (HCT, MCV, MCHC, WBC, PLT, dan seterusnya).
