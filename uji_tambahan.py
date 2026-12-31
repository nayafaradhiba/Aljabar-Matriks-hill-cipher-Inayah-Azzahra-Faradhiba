"""Uji tambahan untuk angka pada Subbab 4.4 sampai 4.6 laporan.

Letakkan berkas ini di folder hill-cipher, lalu jalankan: python uji_tambahan.py
"""
import random

import hill_cipher as hc


def kali(K, data):
    return [v for i in range(0, len(data), 2)
            for v in ((K[0][0] * data[i] + K[0][1] * data[i + 1]) % 256,
                      (K[1][0] * data[i] + K[1][1] * data[i + 1]) % 256)]


# 1. Contoh Sutoyo dkk. (2024)
acuan = [233, 69, 188, 235, 230, 64, 185, 28, 203, 58]
simbol = hc.enkripsi("NUSANTARAX", [[3, 3], [2, 5]])[0]
nilai = [hc.SIMBOL.index(s) for s in simbol]
print("NUSANTARAX:", nilai, "sesuai" if nilai == acuan else "BERBEDA")

# 2. Mencari kunci dari dua blok yang diketahui
P, C = [[72, 105], [97, 44]], [[129, 208], [154, 147]]
print("Kunci dari P dan C:", hc.kali_matriks_mod(C, hc.invers_matriks_mod(P, 256), 256))

# 3. Kunci salah yang tetap menghasilkan teks yang sah
K = [[4, 1], [3, 2]]
data = [129, 154, 208, 147, 178, 196, 216, 162]
acak = random.Random(2026)
lolos = n = 0
while n < 20000:
    L = [[acak.randrange(256), acak.randrange(256)], [acak.randrange(256), acak.randrange(256)]]
    if (L[0][0] * L[1][1] - L[0][1] * L[1][0]) % 2 == 0 or L == K:
        continue
    n += 1
    hasil = kali(hc.invers_matriks_mod(L, 256), data)
    if hasil[-1] == 0:
        hasil.pop()
    try:
        bytes(hasil).decode("utf-8")
        lolos += 1
    except UnicodeDecodeError:
        pass
print(f"Kunci salah yang lolos: {lolos} dari {n} ({100 * lolos / n:.1f}%)")
