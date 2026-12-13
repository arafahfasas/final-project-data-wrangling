# Final Report: Data Wrangling pada Dataset Spotify Songs

> **Tim:** [isi nama anggota · kelompok · NRP]
> **Institusi:** Institut Teknologi Sepuluh Nopember

---

## Ringkasan Eksekutif

Laporan ini mendokumentasikan proses data wrangling pada dataset fitur audio lagu Spotify (`spotify_songs.csv`, 32.833 baris, 23 variabel), mulai dari pemahaman data, penilaian kualitas, pembersihan dan transformasi, validasi otomatis, hingga analisis eksploratif.

Hasil utama:

- Konsistensi format tanggal adalah masalah kualitas terbesar (94,26% sebelum preprocessing); indikator lain sudah di atas 99,99%.
- Preprocessing menghasilkan dua dataset: `df_main` (32.833 baris) dan `df_unique` (28.356 lagu unik), serta tabel integrasi genre × dekade (43 baris).
- Enam validation checks otomatis semuanya **PASS**.
- Sensitivity analysis durasi menunjukkan kesimpulan relatif stabil terhadap keputusan *keep all* vs *IQR trim*, dengan satu pengecualian (edm 2000-an).
- Tiga pertanyaan analitis terjawab: edm dan rap paling terpisah antar genre, tidak ada fitur audio dominan terhadap popularitas, dan musik makin energetik relatif terhadap valence serta makin pendek dari dekade ke dekade.

---

## 1. Pendahuluan

### 1.1 Latar belakang

Fitur audio Spotify dikumpulkan dari playlist berbagai genre. Data mentah memuat missing values, duplikasi lintas playlist, dan format tanggal campuran yang dapat membiaskan analisis bila tidak ditangani.

### 1.2 Tujuan

1. Menilai kualitas data secara terukur.
2. Membersihkan dan mentransformasi data dengan keputusan metodologis yang terdokumentasi.
3. Memvalidasi pipeline dan memastikan reproducibility.
4. Menjawab tiga pertanyaan analitis:
   - **Q1.** Bagaimana karakteristik fitur audio menjadi tanda pembeda antar genre?
   - **Q2.** Apa saja faktor yang berpengaruh terhadap popularitas sebuah lagu?
   - **Q3.** Bagaimana karakteristik musik berubah dari waktu ke waktu?

---

## 2. Data Gathering and Understanding

### 2.1 Sumber dan karakteristik dataset

Sumber: `spotify_songs.csv` (satu berkas, disediakan dosen pengampu). Definisi fitur mengikuti Spotify Web API.

| Karakteristik | Nilai |
|---|---|
| Jumlah baris | 32.833 |
| Jumlah variabel | 23 (13 numerik, 10 kategorik) |
| Lagu unik (`track_id`) | 28.356 |
| Genre / subgenre | 6 / 24 |
| Jumlah playlist | 471 |
| Rentang tahun rilis | 1950-an sampai 2020-an (sekitar 71% dirilis pada 2010-an) |

Fitur audio utama: `danceability`, `energy`, `valence`, `speechiness`, `acousticness`, `instrumentalness` (skala 0–1), `tempo` (BPM), `loudness` (dB); variabel lain: `liveness`, `key`, `mode`, `duration_ms`, `track_popularity` (0–100).

### 2.2 Alur data wrangling

| Notebook | Tahap | Output |
|---|---|---|
| `01_data_understanding.ipynb` | Profil dataset dan rumusan pertanyaan | Pemahaman dataset |
| `02_quality_assesment.ipynb` | Penilaian kualitas dan indikator baseline | Daftar masalah |
| `03_cleaning_transformation.ipynb` | Cleaning, transformation, integration, sensitivity analysis | `processed_main.csv`, `processed_unique_tracks.csv`, `integrated_genre_trends.csv` |
| `04_Validation_Reproducibility.ipynb` | `run_pipeline()`, validasi, perbandingan sebelum–sesudah | `data_bersih_utama.csv`, `data_bersih_lagu_unik.csv`, `quality_comparison.csv` |
| `05_explarotary_analysis.ipynb` | EDA | Temuan dan interpretasi |

---

## 3. Data Quality Assessment

### 3.1 Masalah yang teridentifikasi

| Masalah | Bukti | Tindak lanjut |
|---|---|---|
| Missing values | `track_name`, `track_artist`, `track_album_name` masing-masing 5 baris (0,0152%), selalu muncul bersamaan | Diisi `"Unknown"` |
| Duplikasi | 0 duplikat eksak; 4.477 baris dengan `track_id` berulang lintas playlist (28.356 unik dari 32.833); 582 duplikat pada (`playlist_id`, `track_id`) namun 0 bila `playlist_subgenre` disertakan; 1.243 baris duplikat potensial (judul dan artis dalam playlist yang sama) | Dibagi menjadi `df_main` dan `df_unique` |
| Format tanggal tidak konsisten | `track_album_release_date` bertipe teks dengan tiga format: `YYYY-MM-DD` 30.947, `YYYY` 1.855, `YYYY-MM` 31 | Diparse menjadi `release_year` |
| Nilai tidak valid | `tempo ≤ 0` pada 1 baris; `loudness > 0` dB pada 6 baris | `tempo` menjadi NaN; `loudness` tidak diubah |
| Outlier dan distribusi miring | Outlier IQR (1,5 × IQR) tinggi pada `instrumentalness` 21,41%, `speechiness` 9,67%, `acousticness` 6,72%, `liveness` 5,61%, `duration_ms` 4,22%. Fitur seperti `instrumentalness`, `speechiness`, `acousticness` miring ke kanan; `loudness` miring ke kiri | Tidak dilakukan pembersihan |

### 3.2 Data quality indicators (sebelum preprocessing)

| Indikator | Nilai | Definisi |
|---|---|---|
| Completeness | 99,998% | Proporsi sel yang tidak kosong |
| Uniqueness (key) | 100% | 1 − duplikat pada kunci (`playlist_id`, `track_id`, `playlist_subgenre`) |
| Validity | 99,997% | Baris dengan popularity 0–100, danceability dan energy 0–1, tempo > 0, durasi > 0 |
| Consistency (tanggal) | 94,256% | Baris dengan tanggal rilis berformat lengkap `YYYY-MM-DD` |

Satu-satunya indikator yang jauh dari 100% adalah konsistensi format tanggal.

---

## 4. Data Cleaning and Transformation

### 4.1 Penanganan missing values dan perbandingan metode

| Metode | Perlakuan | Konsekuensi | Keputusan |
|---|---|---|---|
| Hapus baris | Membuang 5 baris (32.828 baris tersisa) | Lima lagu hilang padahal fitur audionya lengkap | Tidak dipakai untuk kolom teks |
| Imputasi median | Mengisi dengan median kolom | Hanya bermakna untuk kolom numerik, sedangkan yang kosong adalah kolom teks | Tersedia sebagai opsi pada fungsi pipeline, tidak dipakai |
| Isi `"Unknown"` | Mengganti kosong dengan placeholder | Seluruh 32.833 baris tetap, label eksplisit | **Dipilih** untuk 3 kolom teks |

Jumlah missing sebelum → sesudah: `track_name` 5 → 0, `track_artist` 5 → 0, `track_album_name` 5 → 0. Untuk `tempo`, satu nilai `≤ 0` diubah menjadi NaN (0 → 1) dan **sengaja dipertahankan sebagai NaN** sebagai keputusan tim.

### 4.2 Proses cleaning, transformation, dan integration

| Tahap | Perlakuan dan hasil | Alasan |
|---|---|---|
| Cleaning: duplikasi | `df_main` 32.833 baris; `df_unique` 28.356 lagu (4.477 baris diringkas, diurutkan deterministik berdasarkan `track_id`, `playlist_genre`, `playlist_subgenre`, `playlist_id`) | Profil genre butuh semua keanggotaan playlist; korelasi butuh tiap lagu dihitung sekali |
| Cleaning: tanggal dan tempo | Tiga format → `release_year` (0 NA); `tempo ≤ 0` → NaN (1 baris) | Format seragam agar bisa diurutkan; tempo 0 BPM tidak mungkin |
| Transformation: fitur | `release_decade`, `duration_min` (= `duration_ms` ÷ 60.000), `energy_minus_valence`, `instrumental_minus_speech` | Skala lebih mudah dibaca; kontras suasana dan kontras vokal antar lagu |
| Transformation: agregasi | Median dan IQR per genre dan per dekade; pivot genre × dekade | Ringkasan tiap kelompok yang dapat dibandingkan |
| Integration | Merge tabel genre × dekade (43 baris) dengan baseline genre (6 baris), `many_to_one` → 43 baris, 0 missing | Membandingkan tiap dekade dengan baseline genre-nya (kolom `*_shift_from_genre`) |

### 4.3 Sensitivity analysis: durasi lagu

Dua keputusan preprocessing pada `duration_min` dibandingkan:

- **Keep all:** semua durasi valid dipertahankan.
- **IQR trim:** durasi di luar [1,48; 5,88] menit dibuang (1.359 dari 32.833 baris, 4,14%).

**Median `duration_min` per genre (menit):**

| Genre | Keep all | IQR trim | Selisih |
|---|---|---|---|
| edm | 3,40 | 3,35 | −0,05 |
| latin | 3,51 | 3,50 | −0,01 |
| pop | 3,52 | 3,51 | −0,01 |
| r&b | 3,87 | 3,83 | −0,04 |
| rap | 3,51 | 3,50 | −0,01 |
| rock | 3,96 | 3,90 | −0,06 |

**Median `duration_min` rilisan 2000-an (menit):**

| Genre | Keep all | IQR trim | Selisih |
|---|---|---|---|
| edm | 4,580 | 3,690 | **−0,890** |
| latin | 3,810 | 3,800 | −0,010 |
| pop | 3,785 | 3,740 | −0,045 |
| r&b | 4,180 | 4,150 | −0,030 |
| rap | 4,160 | 4,135 | −0,025 |
| rock | 3,880 | 3,850 | −0,030 |

**Hasil:** median per genre hampir tidak berubah (selisih maksimal 0,06 menit), sehingga kesimpulan relatif stabil. Pengecualian: median edm 2000-an turun 0,89 menit (n = 160), sehingga temuan untuk kelompok itu sensitif terhadap keputusan ini. **Keputusan akhir: keep all**, karena durasi panjang adalah nilai asli musik.

### 4.4 Dokumentasi keputusan metodologis

| Isu | Keputusan | Alternatif yang dipertimbangkan |
|---|---|---|
| Missing teks | Isi `"Unknown"` | Hapus baris; imputasi median |
| Duplikasi lintas playlist | Dua dataset (`df_main`, `df_unique`) | Satu dataset saja |
| Format tanggal campuran | Parse ke `release_year` dan `release_decade` | Membuang baris berformat tidak lengkap |
| `tempo ≤ 0` | Diubah menjadi NaN dan dipertahankan | Menghapus baris |
| Durasi ekstrem | Keep all | IQR trim |
| Outlier dan distribusi miring | Tidak dilakukan pembersihan | – |

---

## 5. Data Validation and Reproducibility

### 5.1 Automated validation checks

Enam aturan dievaluasi sebagai True/False, dikumpulkan dalam `validation_df` (PASS/FAIL), dan dijaga dengan `assert` sehingga pipeline berhenti bila ada yang FAIL.

| No | Check | Isi pemeriksaan | Hasil |
|---|---|---|---|
| 1 | Required Columns Exist | 17 kolom wajib (identitas, fitur audio, variabel turunan) hadir | PASS |
| 2 | Data Types Correct | `release_year` integer; `duration_min` float | PASS |
| 3 | Domain Constraints Valid | popularity 0–100, danceability dan energy 0–1, tempo > 0 (NaN dikecualikan), `duration_ms` > 0 | PASS |
| 4 | Identifiers Unique | `track_id` unik di `df_unik`; kunci (`playlist_id`, `track_id`, `playlist_subgenre`) tanpa duplikat | PASS |
| 5 | Derived Variables Consistent | `duration_min` dan `energy_minus_valence` sesuai rumus (`np.allclose`) | PASS |
| 6 | Merge Structure Preserved | Baris hasil merge = pasangan (genre, dekade) unik; tanpa missing value | PASS |

### 5.2 Perbandingan kualitas sebelum dan sesudah

| Indikator | Sebelum | Sesudah | Δ (poin) |
|---|---|---|---|
| Completeness | 99,998% | ≈ 99,9999% | ≈ +0,002 |
| Uniqueness (key) | 100% | 100% | 0,000 |
| Validity | 99,997% | [isi dari output notebook 04] | – |
| Consistency (tanggal) | 94,256% | 100% | +5,744 |

Catatan:

- Satu nilai `tempo` tetap NaN (asalnya `tempo ≤ 0`) karena keputusan tim, sehingga completeness tidak mencapai tepat 100%.
- Definisi *consistency* berbeda: sebelum = proporsi baris berformat `YYYY-MM-DD` lengkap; sesudah = proporsi `release_year` dalam rentang 1900–2026. Karena semua format diseragamkan menjadi satu tahun, angka sesudah nyaris pasti 100%. Informasi bulan dan hari hilang untuk 1.886 baris yang aslinya hanya `YYYY` atau `YYYY-MM`; analisis hanya memakai tahun dan dekade.

### 5.3 Reproducibility pipeline

- Seluruh preprocessing akhir dibungkus dalam satu fungsi `run_pipeline(df_raw)` yang mengembalikan `df_utama`, `df_unik`, dan `df_integrasi`.
- Input disalin (`df.copy()`) dan urutan sort ditetapkan sebelum deduplikasi, sehingga hasil deterministik.
- `merge(..., validate="many_to_one")` dan `assert` menjaga struktur hasil.
- Output disimpan sebagai CSV, termasuk laporan `quality_comparison.csv`.
- Tidak ada proses acak, sehingga tidak diperlukan seed.
- Notebook dijalankan berurutan 01 → 05 dari data mentah (lihat `README.md` untuk langkah rinci).

---

## 6. Exploratory Data Analysis

### 6.1 Q1: Pembeda karakter antar genre

Median fitur per genre (`df_main`, 32.833 baris):

| Genre | danceability | energy | valence | tempo | speechiness | acousticness | energy − valence | instr. − speech |
|---|---|---|---|---|---|---|---|---|
| edm | 0,659 | 0,830 | 0,370 | 127,1 | 0,060 | 0,019 | **0,422** | −0,038 |
| latin | 0,729 | 0,729 | 0,628 | 111,0 | 0,067 | 0,139 | 0,084 | −0,062 |
| pop | 0,652 | 0,727 | 0,500 | 120,0 | 0,049 | 0,077 | 0,200 | −0,045 |
| r&b | 0,689 | 0,596 | 0,542 | 108,7 | 0,068 | 0,165 | 0,060 | −0,063 |
| rap | 0,737 | 0,665 | 0,517 | 120,0 | 0,178 | 0,109 | 0,146 | **−0,165** |
| rock | 0,523 | 0,775 | 0,531 | 124,0 | 0,042 | 0,037 | 0,191 | −0,036 |

**Jawaban:** pada dua fitur turunan, edm dan rap paling terpisah dari genre lain. Median `energy_minus_valence` edm 0,422, jauh di atas r&b (0,060) dan latin (0,084). Median `instrumental_minus_speech` rap −0,165, sedangkan genre lain berkisar −0,036 sampai −0,063. Edm dan rock bersebaran lebar di dalam genre (IQR `energy_minus_valence` 0,397 dan 0,412).

**Pengaruh preprocessing:** profil genre memakai `df_main` agar lagu crossover tetap terwakili di tiap genre; `df_unique` yang diurutkan alfabetis akan condong ke genre berawalan edm dan latin.

### 6.2 Q2: Faktor yang memengaruhi popularitas

Korelasi Spearman dengan `track_popularity` (`df_unique`, 28.356 lagu):

| Fitur | ρ |
|---|---|
| instrumentalness | −0,166 |
| release_year | +0,150 |
| acousticness | +0,125 |
| duration_min | −0,121 |
| energy | −0,110 |
| instrumental_minus_speech | −0,093 |
| energy_minus_valence | −0,083 |
| danceability | +0,047 |
| valence | +0,026 |
| tempo | −0,010 |
| speechiness | +0,001 |

Median popularitas per genre: pop 52, latin 50, rap 47, rock 46, r&b 44, edm 36.

**Jawaban:** tidak ada satu fitur audio yang dominan (|ρ| terbesar 0,166). Perbedaan antar genre lebih jelas (pop 52 vs edm 36). Faktor di luar fitur audio kemungkinan berperan; ini interpretasi, bukan hasil uji.

**Pengaruh preprocessing:** korelasi dihitung pada `df_unique` agar tiap lagu setara; `df_main` akan memberi bobot lebih pada lagu yang muncul di banyak playlist. Perbandingan genre memakai `df_main`.

### 6.3 Q3: Perubahan karakter musik antar dekade

Median `energy_minus_valence` per dekade (`df_unique`):

| Dekade | Median | Jumlah lagu |
|---|---|---|
| 1960-an | −0,032 | 132 |
| 1970-an | 0,024 | 783 |
| 1980-an | 0,048 | 1.090 |
| 1990-an | 0,057 | 2.081 |
| 2000-an | 0,095 | 3.807 |
| 2010-an | 0,220 | 19.834 |
| 2020-an | 0,180 | 626 |

Dekade 1950-an (n = 3) tidak ditampilkan.

Pergeseran median `energy_minus_valence` dari baseline genre:

| Genre | 2000-an | 2010-an | 2020-an |
|---|---|---|---|
| edm | −0,290 | +0,007 | −0,015 |
| latin | −0,051 | +0,016 | −0,017 |
| pop | −0,002 | +0,006 | −0,070 |
| r&b | −0,068 | +0,049 | +0,016 |
| rap | −0,060 | +0,033 | −0,012 |
| rock | +0,059 | +0,141 | +0,264 |

**Jawaban:** musik makin energetik relatif terhadap valence, terutama rock (+0,059 → +0,264). Nilai 2010-an lebih dari dua kali nilai 2000-an dan sekitar empat kali nilai 1990-an. Durasi median turun dari 4,36 menit (1990-an) ke 3,15 menit (2020-an). Penurunan pada 2020-an perlu dibaca hati-hati karena jumlah lagunya jauh lebih sedikit (626 lagu unik; 48–184 per genre).

**Pengaruh preprocessing:** dekade diturunkan dari `release_year` hasil parsing tiga format tanggal; tanpa tahap ini, baris berformat `YYYY` dan `YYYY-MM` tidak dapat ditempatkan pada dekade yang benar. Trim durasi hanya mengubah median edm 2000-an (−0,89 menit).

---

## 7. Kesimpulan

1. **Kualitas data:** masalah terbesar adalah format tanggal campuran (94,26% konsisten); missing values dan nilai tidak valid sangat kecil. Seluruh masalah yang ditindaklanjuti kini lolos enam validation checks.
2. **Preprocessing:** pemisahan `df_main` dan `df_unique`, parsing tanggal, dan fitur turunan memungkinkan analisis genre, popularitas, dan tren dekade dilakukan pada unit yang tepat.
3. **Sensitivity analysis:** keputusan *keep all* vs *IQR trim* tidak mengubah kesimpulan, kecuali untuk edm 2000-an.
4. **Temuan:** edm dan rap paling terpisah antar genre; popularitas tidak ditentukan satu fitur audio; musik makin energetik relatif terhadap valence dan makin pendek.

## 8. Keterbatasan

- Data 2020-an dan dekade lama (sebelum 1990-an) berjumlah sedikit, sehingga tren pada dekade tersebut kurang stabil.
- Korelasi popularitas lemah dan tidak menunjukkan sebab-akibat.
- Genre didasarkan pada label playlist, bukan label lagu, sehingga lagu crossover dapat muncul di beberapa genre.
- Informasi bulan dan hari hilang untuk 1.886 baris yang aslinya hanya berformat `YYYY` atau `YYYY-MM`.
- Perbandingan consistency sebelum dan sesudah memakai definisi yang berbeda (lihat catatan pada bagian 5.2).
- Satu nilai `tempo` dipertahankan sebagai NaN sehingga tidak ikut dalam perhitungan yang memakai `tempo`.
