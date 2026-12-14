# Final Project Data Wrangling: Spotify Songs

Proyek data wrangling end-to-end pada dataset fitur audio lagu Spotify, mulai dari pemahaman data, penilaian kualitas, pembersihan dan transformasi, validasi otomatis, hingga analisis eksploratif (EDA).

## Anggota Kelompok
1. Muhamad Arafah Dinejad Fasas - NRP 5052251015
2. Rasya Farid Hartadi - NRP 5052251043

---

## Daftar Isi

1. [Tujuan Proyek](#1-tujuan-proyek)
2. [Deskripsi Dataset](#2-deskripsi-dataset)
3. [Metodologi](#3-metodologi)
4. [Temuan Utama](#4-temuan-utama)
5. [Reproducibility](#5-reproducibility)
6. [Kontribusi Anggota](#6-kontribusi-anggota)
7. [Link Kaggle](#7-link-kaggle)

---

## 1. Tujuan Proyek

Data fitur audio Spotify dikumpulkan dari playlist berbagai genre. Data mentahnya memuat missing values, duplikasi lintas playlist, dan format tanggal campuran yang dapat membiaskan analisis bila tidak ditangani. Tujuan proyek ini:

1. Menilai kualitas data secara terukur (completeness, uniqueness, validity, consistency).
2. Membersihkan dan mentransformasi data dengan keputusan metodologis yang terdokumentasi, termasuk perbandingan metode dan sensitivity analysis.
3. Memvalidasi hasil secara otomatis dan memastikan pipeline dapat direproduksi.
4. Menjawab tiga pertanyaan analitis:
   - **Q1.** Bagaimana karakteristik fitur audio (danceability, energy, dll.) menjadi tanda pembeda antar genre?
   - **Q2.** Apa saja faktor yang berpengaruh terhadap popularitas sebuah lagu (`track_popularity`)?
   - **Q3.** Bagaimana karakteristik musik berubah dari waktu ke waktu?

## 2. Deskripsi Dataset

**Sumber:** `spotify_songs.csv` (satu berkas, disediakan oleh dosen pengampu). Definisi fitur audio mengikuti Spotify Web API.

| Karakteristik | Nilai |
|---|---|
| Jumlah baris | 32.833 |
| Jumlah variabel | 23 (13 numerik, 10 kategorik) |
| Lagu unik (`track_id`) | 28.356 |
| Genre / subgenre | 6 / 24 |
| Jumlah playlist | 471 |
| Rentang tahun rilis | 1950-an sampai 2020-an (sekitar 71% dirilis pada 2010-an) |

Fitur audio utama:

| Fitur | Arti |
|---|---|
| `danceability` | Kelayakan untuk menari (0–1) |
| `energy` | Intensitas dan aktivitas lagu (0–1) |
| `valence` | Positivitas suasana lagu (0–1) |
| `tempo` | Kecepatan lagu (BPM) |
| `speechiness` | Kadar kata terucap (0–1) |
| `acousticness` | Keyakinan lagu bersifat akustik (0–1) |
| `instrumentalness` | Kemungkinan lagu tanpa vokal (0–1) |
| `loudness` | Kenyaringan rata-rata (dB) |

Variabel lain: `liveness`, `key`, `mode`, `duration_ms`, `track_popularity` (0–100), serta kolom metadata (`track_id`, `track_name`, `track_artist`, `track_album_name`, `track_album_release_date`, `playlist_id`, `playlist_genre`, `playlist_subgenre`, dll.).

### Masalah kualitas yang ditemukan

| Masalah | Bukti | Tindak lanjut |
|---|---|---|
| Missing values | `track_name`, `track_artist`, `track_album_name` masing-masing 5 baris (0,0152%) | Diisi `"Unknown"` |
| Duplikasi | 0 duplikat eksak; 4.477 baris dengan `track_id` berulang lintas playlist; 0 duplikat bila `playlist_subgenre` disertakan pada kunci | Dibagi menjadi `df_main` dan `df_unique` |
| Format tanggal tidak konsisten | Tiga format: `YYYY-MM-DD` 30.947, `YYYY` 1.855, `YYYY-MM` 31 | Diparse menjadi `release_year` |
| Nilai tidak valid | `tempo ≤ 0` pada 1 baris; `loudness > 0` dB pada 6 baris | `tempo` diubah menjadi NaN; `loudness` tidak diubah |
| Outlier dan distribusi miring | Outlier IQR tinggi pada `instrumentalness` (21,41%), `speechiness` (9,67%), `acousticness` (6,72%) | Tidak dilakukan pembersihan |

## 3. Metodologi

Alur kerja terdiri dari lima notebook yang dijalankan berurutan:

| Notebook | Tahap | Output utama |
|---|---|---|
| `01_data_understanding.ipynb` | Profil dimensi, tipe data, missing, duplikasi; rumusan tiga pertanyaan | Pemahaman dataset |
| `02_quality_assesment.ipynb` | Missing, duplikat, nilai tidak valid, outlier, empat indikator kualitas | Daftar masalah dan baseline indikator |
| `03_cleaning_transformation.ipynb` | Cleaning, transformation, integration, sensitivity analysis | `processed_main.csv`, `processed_unique_tracks.csv`, `integrated_genre_trends.csv` |
| `04_Validation_Reproducibility.ipynb` | Fungsi `run_pipeline()`, enam validation checks, perbandingan sebelum–sesudah | `data_bersih_utama.csv`, `data_bersih_lagu_unik.csv`, `quality_comparison.csv` |
| `05_explarotary_analysis.ipynb` | Statistik ringkas dan visualisasi untuk menjawab tiga pertanyaan | Temuan dan interpretasi |

### Data cleaning

- **Missing values.** Tiga metode dibandingkan: hapus baris, imputasi median, dan isi placeholder. Dipilih `fillna("Unknown")` pada tiga kolom teks agar seluruh 32.833 baris tetap dipakai dan fitur audionya yang lengkap tidak terbuang. Imputasi median hanya bermakna untuk kolom numerik, sedangkan kolom yang kosong adalah kolom teks.
- **Tanggal.** Tiga format diseragamkan menjadi `release_year`, lalu `release_decade`.
- **Tempo tidak valid.** Satu nilai `tempo ≤ 0` diubah menjadi NaN dan **sengaja dipertahankan** sebagai NaN (keputusan tim), sehingga completeness setelah preprocessing sedikit di bawah 100%.
- **Duplikasi.** Dua dataset dengan tujuan berbeda: `df_main` (32.833 baris, untuk profil genre) dan `df_unique` (28.356 lagu, untuk korelasi dan tren agar tiap lagu dihitung sekali). Pengurutan dilakukan secara deterministik sebelum `drop_duplicates`.

### Transformation dan integration

- **Fitur turunan:** `release_decade`, `duration_min`, `energy_minus_valence`, `instrumental_minus_speech`.
- **Agregasi dan pivot:** median dan IQR per genre dan per dekade; pivot genre × dekade.
- **Integrasi:** tabel genre × dekade (43 baris) digabung dengan baseline genre (6 baris) secara `many_to_one`, menghasilkan 43 baris tanpa missing value dan kolom pergeseran terhadap baseline genre (`ev_shift_from_genre`, dll.).

### Sensitivity analysis

Dua keputusan preprocessing pada `duration_min` dibandingkan: **keep all** (semua durasi dipertahankan) dan **IQR trim** (durasi di luar [1,48; 5,88] menit dibuang; 1.359 baris atau 4,14%). Selisih median per genre paling besar 0,06 menit. Keputusan akhir: **keep all**, karena durasi panjang adalah nilai asli musik.

### Validasi otomatis

Enam aturan dievaluasi sebagai True/False, dikumpulkan dalam `validation_df` (PASS/FAIL), dan dijaga dengan `assert` sehingga pipeline berhenti bila ada yang FAIL:

1. Required Columns Exist (17 kolom wajib)
2. Data Types Correct
3. Domain Constraints Valid
4. Identifiers Unique
5. Derived Variables Consistent
6. Merge Structure Preserved

Hasil: **6 dari 6 PASS**.

### Perbandingan kualitas sebelum dan sesudah

| Indikator | Sebelum | Sesudah |
|---|---|---|
| Completeness | 99,998% | sekitar 99,9999% (satu NaN pada `tempo` dipertahankan) |
| Uniqueness (key) | 100% | 100% |
| Validity | 99,997% | sesuaikan dengan output notebook 04 |
| Consistency (tanggal) | 94,256% | 100% |

> **Catatan:** definisi *consistency* berbeda. Sebelum: proporsi baris berformat `YYYY-MM-DD` lengkap. Sesudah: proporsi `release_year` dalam rentang 1900–2026. Isi kolom Sesudah mengikuti output notebook 04 terbaru setelah dijalankan ulang.

## 4. Temuan Utama

**Q1. Pembeda antar genre.** Pada dua fitur turunan, **edm** dan **rap** paling terpisah dari genre lain. Median `energy_minus_valence` edm 0,422, jauh di atas r&b (0,060) dan latin (0,084). Median `instrumental_minus_speech` rap −0,165, sedangkan genre lain berkisar −0,036 sampai −0,063. Edm dan rock bersebaran lebar di dalam genre (IQR `energy_minus_valence` 0,397 dan 0,412).

**Q2. Faktor popularitas.** Tidak ada satu fitur audio yang dominan. Korelasi Spearman terbesar hanya |ρ| = 0,166 (`instrumentalness`, negatif), diikuti `release_year` (+0,150) dan `acousticness` (+0,125). Perbedaan antar genre lebih jelas: median popularitas pop 52 dan latin 50 dibanding edm 36. Faktor di luar fitur audio kemungkinan berperan (interpretasi, bukan hasil uji).

**Q3. Perubahan dari waktu ke waktu.** Median `energy_minus_valence` (lagu unik) naik dari −0,032 (1960-an) menjadi 0,057 (1990-an), 0,220 (2010-an), lalu 0,180 (2020-an). Rock paling konsisten bergeser dari baseline genre (+0,059 → +0,141 → +0,264 pada 2000-an → 2020-an). Durasi median turun dari 4,36 menit (1990-an) menjadi 3,15 menit (2020-an). Data 2020-an jauh lebih sedikit (626 lagu unik, dan hanya 48–184 per genre) sehingga perlu dibaca hati-hati.

**Pengaruh preprocessing.**

- Profil genre memakai `df_main` agar lagu crossover tetap terwakili di tiap genre; korelasi memakai `df_unique` agar tiap lagu setara.
- Tren dekade bergantung pada parsing `release_year`; tanpa itu, baris berformat `YYYY` dan `YYYY-MM` tidak dapat ditempatkan pada dekade yang benar.
- IQR trim durasi hanya mengubah satu kelompok secara berarti: median edm 2000-an turun 0,89 menit (n = 160), sehingga temuan untuk kelompok itu sensitif terhadap keputusan ini.

## 5. Reproducibility

### Prasyarat

- Python 3.13 (kernel yang dipakai pada notebook; versi 3.10+ umumnya cukup)
- Paket: `pandas`, `numpy`, `matplotlib`, `seaborn`, `jupyter`

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install pandas numpy matplotlib seaborn jupyter
```

### Langkah menjalankan

1. Letakkan `spotify_songs.csv` di `data/raw/`.
2. Buat folder `data/processed/` dan `reports/` bila belum ada.
3. **Sesuaikan path.** Beberapa notebook masih memakai path absolut Windows pada sel pertama. Ganti dengan path di komputer Anda, atau gunakan satu variabel dasar, misalnya:
   ```python
   from pathlib import Path
   BASE = Path("..")                          # akar proyek relatif terhadap folder notebooks/
   RAW = BASE / "data" / "raw" / "spotify_songs.csv"
   PROCESSED = BASE / "data" / "processed"
   ```
4. Jalankan notebook **secara berurutan** (01 → 05) dengan *Restart & Run All*:
   ```bash
   jupyter lab notebooks/
   ```
5. Pastikan tidak ada `AssertionError` pada notebook 04; seluruh check harus berstatus PASS.

### Jaminan reproducibility

- Seluruh preprocessing akhir dibungkus dalam satu fungsi `run_pipeline(df_raw)` yang mengembalikan `df_utama`, `df_unik`, dan `df_integrasi`.
- Input disalin (`df.copy()`) dan urutan sort ditetapkan sebelum deduplikasi, sehingga hasil deterministik.
- `merge(..., validate="many_to_one")` dan `assert` menjaga struktur hasil.
- Seluruh output disimpan sebagai CSV, termasuk laporan `reports/quality_comparison.csv`.
- Tidak ada proses acak (tanpa sampling atau model stokastik), sehingga tidak diperlukan seed.

## 6. Konstribusi Anggota
### Muhamad Arafah Dinejad Fasas NRP 5052251015
1. Mengerjakan Task A, B, C, dan E
2. Mendesain PPT
### Rasya Farid Hartadi NRP 5052251043
1. Mengerjakan Task D dan F
2. Mengedit video presentasi 

## 7. Link Kaggle
[https://www.kaggle.com/datasets/rasyafarid/spotify-songs-cleaned-dataset](https://www.kaggle.com/datasets/rasyafarid/spotify-genre-data)

## DISCLAIMER PENGGUNAAN AI
Kelompok kami menerima bantuan AI dalam aspek terkait teknis program seperti penulisan sintaks. Tetapi, seluruh pengambilan keputusan terkait langkah-langkah data wrangling dan penyusunan masalah analitis itu sepenuhnya datang dari kami sendiri.
