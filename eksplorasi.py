"""Perhitungan modul eksplorasi: operasi dasar, OBE, SPL, dan nilai eigen.

Modul ini tidak ikut menentukan hasil enkripsi. Bilangan real dihitung
dengan Fraction supaya pecahan seperti 1/5 tetap tepat.
"""

from fractions import Fraction
from math import isqrt, sqrt

from hill_cipher import determinan_2x2, gcd, invers_bilangan_mod


def transpose(A):
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def tambah(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def kali_skalar(s, A):
    return [[s * elemen for elemen in baris] for baris in A]


def kali_matriks(A, B):
    """Perkalian matriks biasa, tanpa modulo."""
    return [
        [sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))]
        for i in range(len(A))
    ]


def obe(M, kolom_pivot, m=None):
    """Eliminasi Gauss-Jordan pada matriks gabungan M.

    kolom_pivot adalah banyaknya kolom di sebelah kiri garis.
    Jika m kosong, hitungan memakai bilangan real. Jika m diisi, pembagian
    diganti dengan perkalian invers modulo m.
    Mengembalikan daftar langkah (keterangan, matriks) dan jumlah pivot.
    """
    def rapikan(x):
        return Fraction(x) if m is None else x % m

    def bisa_jadi_pivot(x):
        return x != 0 if m is None else gcd(x, m) == 1

    M = [[rapikan(x) for x in baris] for baris in M]
    langkah = [("Matriks awal", [baris[:] for baris in M])]
    r = 0  # baris tempat pivot berikutnya

    for kolom in range(kolom_pivot):
        calon = [i for i in range(r, len(M)) if bisa_jadi_pivot(M[i][kolom])]
        if not calon:
            continue

        # 1. Pertukaran baris
        if calon[0] != r:
            M[r], M[calon[0]] = M[calon[0]], M[r]
            langkah.append((f"Tukar R{r + 1} dengan R{calon[0] + 1}", [b[:] for b in M]))

        # 2. Perkalian baris dengan skalar tak nol supaya pivot menjadi 1
        if M[r][kolom] != 1:
            if m is None:
                pengali = 1 / M[r][kolom]
            else:
                pengali = invers_bilangan_mod(M[r][kolom], m)
            M[r] = [rapikan(pengali * x) for x in M[r]]
            langkah.append((f"R{r + 1} dikali {pengali}", [b[:] for b in M]))

        # 3. Penjumlahan dengan kelipatan baris lain supaya kolom pivot menjadi 0
        for i in range(len(M)):
            faktor = M[i][kolom]
            if i != r and faktor != 0:
                M[i] = [rapikan(M[i][j] - faktor * M[r][j]) for j in range(len(M[i]))]
                langkah.append((f"R{i + 1} dikurangi ({faktor}) × R{r + 1}", [b[:] for b in M]))

        r += 1
        if r == len(M):
            break

    return langkah, r


def spl_real(K, c):
    """Menyelesaikan K p = c pada bilangan real. Mengembalikan (jenis, solusi, langkah)."""
    langkah, jumlah_pivot = obe([K[0] + [c[0]], K[1] + [c[1]]], 2)
    akhir = langkah[-1][1]
    if jumlah_pivot == 2:
        return "tunggal", (akhir[0][2], akhir[1][2]), langkah
    if any(baris[0] == 0 and baris[1] == 0 and baris[2] != 0 for baris in akhir):
        return "tidak ada", None, langkah
    return "tak hingga", None, langkah


def spl_mod(K, c, m):
    """Mencoba semua pasangan (p1, p2) dan mengumpulkan yang memenuhi K p = c mod m."""
    return [
        (p1, p2)
        for p1 in range(m)
        for p2 in range(m)
        if (K[0][0] * p1 + K[0][1] * p2 - c[0]) % m == 0
        and (K[1][0] * p1 + K[1][1] * p2 - c[1]) % m == 0
    ]


def eigen_2x2(K):
    """Nilai dan vektor eigen real dari lambda^2 - trace*lambda + det = 0.

    Mengembalikan (diskriminan, daftar pasangan (lambda, v)).
    Daftar kosong berarti tidak ada nilai eigen real.
    """
    (a, b), (c, d) = K
    trace = a + d
    diskriminan = trace**2 - 4 * determinan_2x2(K)
    if diskriminan < 0:
        return diskriminan, []

    if isqrt(diskriminan) ** 2 == diskriminan:
        akar = Fraction(isqrt(diskriminan))  # hasil tepat
    else:
        akar = sqrt(diskriminan)  # hasil pembulatan

    if b == 0 and c == 0:  # matriks diagonal
        return diskriminan, [(Fraction(a), (1, 0)), (Fraction(d), (0, 1))]

    nilai = [(trace + akar) / 2]
    if diskriminan != 0:
        nilai.append((trace - akar) / 2)

    pasangan = []
    for lam in nilai:
        # Dari (K - lambda I)v = 0: ambil v yang memenuhi salah satu baris tak nol.
        v = (b, lam - a) if b != 0 else (lam - d, c)
        if isinstance(lam, Fraction):
            v = sederhanakan(v)
        pasangan.append((lam, v))
    return diskriminan, pasangan


def sederhanakan(v):
    """Mengubah vektor pecahan menjadi vektor bilangan bulat terkecil."""
    x, y = Fraction(v[0]), Fraction(v[1])
    penyebut = x.denominator * y.denominator
    x, y = int(x * penyebut), int(y * penyebut)
    faktor = gcd(x, abs(y))
    if x < 0 or (x == 0 and y < 0):
        faktor = -faktor
    return x // faktor, y // faktor
