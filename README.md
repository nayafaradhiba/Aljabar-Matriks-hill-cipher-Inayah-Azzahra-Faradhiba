# Aplikasi Hill Cipher

Aplikasi *web* untuk mengenkripsi dan mendekripsi pesan teks dengan metode *Hill Cipher*. Aplikasi menggunakan matriks kunci berordo 2×2 dan modulus 256, serta menampilkan langkah perhitungannya. Aplikasi ini merupakan proyek mata kuliah Aljabar Matriks, Politeknik Caltex Riau.

Aplikasi dibuat untuk pembelajaran. Jangan menggunakannya untuk melindungi data rahasia.

## Kebutuhan

- Python 3.11 atau yang lebih baru
- Koneksi internet saat memasang pustaka
- Pustaka Streamlit 1.69.0, sesuai `requirements.txt`

## Cara menjalankan

Salin hanya isi blok perintah, lalu jalankan satu per satu. Perintah berikut dijalankan tanpa mengaktifkan lingkungan virtual, sehingga tidak terhalang pembatasan skrip di PowerShell.

Ekstrak folder proyek ini, lalu buka terminal di dalam folder yang memuat `app.py`.

### Windows

Buat lingkungan virtual.

```
python -m venv .venv
```

Pasang pustaka.

```
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Jalankan aplikasi.

```
.venv\Scripts\python.exe -m streamlit run app.py
```

### macOS atau Linux

Buat lingkungan virtual.

```
python3 -m venv .venv
```

Pasang pustaka.

```
.venv/bin/python -m pip install -r requirements.txt
```

Jalankan aplikasi.

```
.venv/bin/python -m streamlit run app.py
```

### Membuka dan menghentikan aplikasi

Buka http://localhost:8501 apabila peramban tidak terbuka otomatis. Tekan Ctrl+C di terminal untuk menghentikan aplikasi. Setelah pemasangan pertama, cukup jalankan perintah terakhir.

## Cara menggunakan

1. **Enkripsi:** tulis pesan, isi matriks kunci, lalu tekan tombol Enkripsi. Kunci ditolak apabila determinannya genap atau nol.
2. **Dekripsi:** tulis atau tempel cipherteks, isi kunci yang dipakai saat enkripsi, lalu tekan tombol Dekripsi. Tidak ada isian yang terisi otomatis dari menu Enkripsi.
3. **Eksplorasi:** pelajari dasar matriks, OBE, SPL, ruang vektor, nilai eigen, dan transformasi linier dari suatu matriks kunci. Menu ini dibuka dengan kunci contoh [[4, 1], [3, 2]] yang dapat diubah.

Contoh: pesan `Hai, 26` dengan kunci [[4, 1], [3, 2]] menghasilkan cipherteks `ģļÐĵ²ÄØ¢`.

## Pengujian

Pengujian hanya memakai pustaka bawaan Python. Pada macOS atau Linux, ganti `python` dengan `python3`.

```
python uji_program.py
```

Perintah tersebut menjalankan seluruh kasus pada `data_uji/kasus_uji.csv`, membandingkan hasil program dengan nilai acuan hitung manual, dan menyimpan hasil kasus uji ke `hasil_uji.csv`. Data pada berkas tersebut disusun khusus untuk proyek ini.

Hasil pengujian tambahan pada laporan dapat diulang dengan perintah berikut.

```
python uji_tambahan.py
```

## Susunan berkas

| Berkas | Isi |
| --- | --- |
| `app.py` | Antarmuka Streamlit |
| `gaya.css` dan `.streamlit/config.toml` | Warna dan gaya tampilan |
| `hill_cipher.py` | Algoritma inti: determinan, gcd, perkalian matriks, invers modulo, enkripsi, dan dekripsi |
| `eksplorasi.py` | Perhitungan OBE, SPL, nilai eigen, dan operasi dasar matriks |
| `uji_program.py` | Pengujian otomatis |
| `uji_tambahan.py` | Contoh pembanding dari Sutoyo dkk. (2024), pencarian kunci dari dua blok yang diketahui, dan percobaan 20.000 kunci salah |
| `data_uji/kasus_uji.csv` | Kasus uji dan nilai acuan |

Determinan, perkalian matriks, invers, OBE, dan nilai eigen dihitung tanpa fungsi matriks siap pakai seperti `numpy.linalg`.

## Keterbatasan

- Kunci hanya berordo 2×2.
- Teks yang memuat karakter NUL ditolak karena *byte* 0 digunakan sebagai penambah.
- Cipherteks dapat memuat spasi. Spasi di awal, di akhir, atau yang berurutan dapat hilang apabila cipherteks dikirim melalui aplikasi yang merapikan teks.
- Kunci yang salah tidak selalu terdeteksi. Hasil dekripsi yang keliru dapat kebetulan membentuk teks yang sah.
- Nilai eigen yang tidak rasional ditampilkan sebagai hasil pembulatan.

