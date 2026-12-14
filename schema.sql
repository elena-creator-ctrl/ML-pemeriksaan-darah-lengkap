-- HemaCheck: jalankan sekali di Supabase > SQL Editor
create table public.profiles(
  id uuid primary key references auth.users(id) on delete cascade,
  nama text not null, email text not null,
  role text not null check (role in ('admin','pendaftaran','atlm','sppk','auditor')),
  aktif boolean not null default true);
create table public.exams(
  id uuid primary key default gen_random_uuid(),
  no text not null unique, pasien text not null, rm text, lahir date, sex text not null check (sex in ('L','P')),
  umur text not null default 'ad', hamil boolean not null default false, kota text, pengirim text,
  status text not null default 'terdaftar' check (status in ('terdaftar','diverifikasi','divalidasi')),
  nilai jsonb not null default '{}', foto text[] not null default '{}', dx text[] not null default '{}', saran text, kesan text, catatan text,
  dibuat timestamptz not null default now(), dibuat_oleh text,
  diverifikasi timestamptz, diverifikasi_oleh text, divalidasi timestamptz, divalidasi_oleh text);
create table public.audit(
  id bigint generated always as identity primary key, waktu timestamptz not null default now(),
  aktor uuid, aktor_nama text, aksi text not null, objek text, detail jsonb);
create table public.city_data(
  id bigint generated always as identity primary key, kota text not null,
  penyakit text not null default 'anemia', kelompok text not null default 'semua',
  tahun int not null check (tahun between 1990 and 2100), nilai numeric not null check (nilai >= 0),
  sumber text, unique(kota,penyakit,kelompok,tahun));

create function public.peran() returns text language sql stable security definer set search_path=public as
$$ select role from profiles where id=auth.uid() and aktif $$;
create function public.nama_saya() returns text language sql stable security definer set search_path=public as
$$ select nama from profiles where id=auth.uid() $$;

-- alur: terdaftar -> diverifikasi (ATLM) -> divalidasi (Sp.PK). Nama dan waktu diisi server.
create function public.jaga_exam() returns trigger language plpgsql security definer set search_path=public as $$
declare r text := peran();
begin
  if r is null then raise exception 'Akun tidak aktif'; end if;
  if tg_op='INSERT' then
    if r not in ('pendaftaran','atlm') then raise exception 'Peran ini tidak boleh mendaftarkan'; end if;
    new.status:='terdaftar'; new.dibuat:=now(); new.dibuat_oleh:=nama_saya();
    new.kesan:=null; new.saran:=null; new.dx:='{}'; new.diverifikasi:=null; new.diverifikasi_oleh:=null; new.divalidasi:=null; new.divalidasi_oleh:=null;
    return new;
  end if;
  if old.status='divalidasi' then raise exception 'Hasil yang sudah divalidasi tidak bisa diubah'; end if;
  if (new.id,new.no,new.pasien,new.rm,new.lahir,new.sex,new.umur,new.hamil,new.kota,new.pengirim,new.dibuat,new.dibuat_oleh)
     is distinct from (old.id,old.no,old.pasien,old.rm,old.lahir,old.sex,old.umur,old.hamil,old.kota,old.pengirim,old.dibuat,old.dibuat_oleh)
     then raise exception 'Identitas tidak bisa diubah'; end if;
  new.diverifikasi:=old.diverifikasi; new.diverifikasi_oleh:=old.diverifikasi_oleh;
  new.divalidasi:=null; new.divalidasi_oleh:=null;
  if old.status='terdaftar' and r='atlm' and new.status in ('terdaftar','diverifikasi') then
    new.kesan:=old.kesan; new.dx:=old.dx;
    if new.status='diverifikasi' then new.diverifikasi:=now(); new.diverifikasi_oleh:=nama_saya(); end if;
  elsif old.status='diverifikasi' and r='sppk' and new.status in ('terdaftar','diverifikasi','divalidasi') then
    if new.nilai is distinct from old.nilai then raise exception 'Nilai hanya diubah ATLM; kembalikan dulu'; end if;
    if new.status='divalidasi' then
      if coalesce(trim(new.kesan),'')='' then raise exception 'Kesan dokter wajib diisi'; end if;
      new.divalidasi:=now(); new.divalidasi_oleh:=nama_saya();
    elsif new.status='terdaftar' then new.diverifikasi:=null; new.diverifikasi_oleh:=null; end if;
  else raise exception 'Peran % tidak boleh melakukan ini pada status %', r, old.status;
  end if;
  return new;
end $$;
create trigger jaga_exam before insert or update on public.exams for each row execute function public.jaga_exam();

-- audit dicatat server; tidak ada izin ubah atau hapus
create function public.catat() returns trigger language plpgsql security definer set search_path=public as $$
declare baris jsonb := to_jsonb(case when tg_op='DELETE' then old else new end);
begin
  insert into audit(aktor,aktor_nama,aksi,objek,detail) values (auth.uid(), nama_saya(), tg_op||' '||tg_table_name,
    coalesce(baris->>'no', baris->>'email', baris->>'kota'), baris - 'foto' - 'pasien' - 'lahir' - 'rm');
  return null;
end $$;
create trigger audit_exam after insert or update on public.exams for each row execute function public.catat();
create trigger audit_akun after insert or update or delete on public.profiles for each row execute function public.catat();
create trigger audit_kota after insert or update or delete on public.city_data for each row execute function public.catat();
create function public.log_aksi(aksi text, objek text default null) returns void language sql security definer set search_path=public as
$$ insert into audit(aktor,aktor_nama,aksi,objek) select auth.uid(), nama_saya(), aksi, objek
   where peran() is not null and aksi in ('MASUK','KELUAR','EKSPOR') $$;

alter table profiles enable row level security;
alter table exams enable row level security;
alter table audit enable row level security;
alter table city_data enable row level security;
create policy lihat_profil on profiles for select using (id=auth.uid() or peran()='admin');
create policy lihat_exam on exams for select using (peran() in ('pendaftaran','atlm','sppk','auditor'));
create policy tambah_exam on exams for insert with check (peran() in ('pendaftaran','atlm'));
create policy ubah_exam on exams for update using (peran() in ('atlm','sppk')) with check (peran() in ('atlm','sppk'));
create policy lihat_audit on audit for select using (peran() in ('admin','auditor'));
create policy lihat_kota on city_data for select using (peran() is not null);
create policy tambah_kota on city_data for insert with check (peran() in ('admin','sppk'));
create policy ubah_kota on city_data for update using (peran() in ('admin','sppk')) with check (peran() in ('admin','sppk'));
create policy hapus_kota on city_data for delete using (peran() in ('admin','sppk'));

insert into storage.buckets(id,name,public) values ('foto','foto',false);
create policy unggah_foto on storage.objects for insert with check (bucket_id='foto' and public.peran() in ('atlm','sppk'));
create policy lihat_foto on storage.objects for select using (bucket_id='foto' and public.peran() in ('atlm','sppk','auditor'));
