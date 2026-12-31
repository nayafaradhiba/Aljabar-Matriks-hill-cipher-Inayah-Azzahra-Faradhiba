"""Menguji program dengan data_uji/kasus_uji.csv. Jalankan: python uji_program.py"""

import csv
import random
import sys
from pathlib import Path

import eksplorasi as eks
import hill_cipher as hc

sys.stdout.reconfigure(encoding="utf-8")  # supaya simbol tampil di Windows
FOLDER = Path(__file__).parent
K = [[4, 1], [3, 2]]
gagal = 0


def periksa(nama, hasil, acuan):
    global gagal
    sesuai = hasil == acuan
    gagal += not sesuai
    print(f"[{'SESUAI' if sesuai else 'GAGAL'}] {nama}: {hasil}")
    return "Sesuai" if sesuai else "Gagal"


print("== Kasus uji (Tabel 4.4) ==")
baris_hasil = []
with open(FOLDER / "data_uji" / "kasus_uji.csv", encoding="utf-8", newline="") as berkas:
    for kasus in csv.DictReader(berkas):
        kunci = [[int(kasus["a"]), int(kasus["b"])], [int(kasus["c"]), int(kasus["d"])]]
        proses = hc.enkripsi if kasus["proses"] == "enkripsi" else hc.dekripsi
        pesan = ""
        try:
            hasil = proses(kasus["masukan"], kunci)[0]
        except ValueError as kesalahan:
            hasil, pesan = "DITOLAK", str(kesalahan)
        status = periksa(f"{kasus['no']}. {kasus['kasus']}", hasil, kasus["acuan"])
        if pesan:
            print("         ", pesan)
        baris_hasil.append({**kasus, "hasil_program": hasil, "pesan": pesan, "status": status})

with open(FOLDER / "hasil_uji.csv", "w", encoding="utf-8-sig", newline="") as berkas:
    penulis = csv.DictWriter(berkas, fieldnames=baris_hasil[0].keys())
    penulis.writeheader()
    penulis.writerows(baris_hasil)

print("\n== Hitung manual dan program (Tabel A.1) ==")
real = eks.obe([K[0] + [1, 0], K[1] + [0, 1]], 2)[0][-1][1]
modulo = eks.obe([K[0] + [1, 0], K[1] + [0, 1]], 2, 256)[0][-1][1]
nilai_eigen = eks.eigen_2x2(K)[1]
periksa("det(K)", hc.determinan_2x2(K), 5)
periksa("gcd(det(K), 256)", hc.gcd(5, 256), 1)
periksa("Invers det(K)", hc.invers_bilangan_mod(5, 256), 205)
periksa("Invers K mod 256", hc.invers_matriks_mod(K, 256), [[154, 51], [153, 52]])
periksa("Invers K mod 256 lewat OBE", [b[2:] for b in modulo], [[154, 51], [153, 52]])
periksa("Simbol 129 dan 154", hc.SIMBOL[129] + hc.SIMBOL[154], "ģļ")
periksa("Invers K real", [[float(x) for x in b[2:]] for b in real], [[0.4, -0.2], [-0.6, 0.8]])
periksa("SPL real", [float(x) for x in eks.spl_real(K, (129, 154))[1]], [20.8, 45.8])
periksa("SPL modulo 256", eks.spl_mod(K, (129, 154), 256), [(72, 97)])
periksa("Nilai eigen", [int(lam) for lam, _ in nilai_eigen], [5, 1])
periksa("Vektor eigen", [v for _, v in nilai_eigen], [(1, 1), (1, -3)])

print("\n== Jumlah solusi SPL (Tabel 4.3) ==")
periksa("det 10, c (0,0)", eks.spl_mod([[4, 2], [1, 3]], (0, 0), 256), [(0, 0), (128, 128)])
periksa("det 10, c (1,0)", eks.spl_mod([[4, 2], [1, 3]], (1, 0), 256), [])
periksa("det 0, c (2,1), modulo", len(eks.spl_mod([[2, 4], [1, 2]], (2, 1), 256)), 256)
periksa("det 0, c (2,1), real", eks.spl_real([[2, 4], [1, 2]], (2, 1))[0], "tak hingga")

print("\n== Uji bolak-balik acak ==")
acak = random.Random(1)  # angka awal tetap supaya hasilnya dapat diulang
benar = jumlah = 0
while jumlah < 1000:
    kunci = [[acak.randint(-300, 300) for _ in range(2)] for _ in range(2)]
    if hc.determinan_2x2(kunci) % 2 == 0:
        continue
    teks = "".join(acak.choice("Aa9 ,.!?\n<*_$é漢🔐") for _ in range(acak.randint(1, 40)))
    jumlah += 1
    benar += hc.dekripsi(hc.enkripsi(teks, kunci)[0], kunci)[0] == teks
periksa("Pesan yang kembali utuh dari 1000 pesan", benar, 1000)

print("\nSemua pengujian sesuai." if gagal == 0 else f"\n{gagal} pengujian gagal.")
sys.exit(gagal > 0)
