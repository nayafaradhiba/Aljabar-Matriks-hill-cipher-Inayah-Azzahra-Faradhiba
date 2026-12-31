"""Algoritma inti Hill Cipher dengan kunci 2x2 dan modulus m.

Determinan, gcd, perkalian matriks, dan invers matriks ditulis dari nol
tanpa memanggil fungsi matriks siap pakai. Matriks disimpan sebagai daftar
dua dimensi, misalnya [[4, 1], [3, 2]].
"""

MODULUS = 256  # satu byte memiliki 256 kemungkinan nilai, yaitu 0 sampai 255


# ---------- Algoritma 3.1: determinan dan validasi kunci ----------

def determinan_2x2(K):
    """det(K) = ad - bc untuk K = [[a, b], [c, d]]."""
    return K[0][0] * K[1][1] - K[0][1] * K[1][0]


def gcd(a, b):
    """Faktor persekutuan terbesar dengan algoritma Euclid."""
    a = abs(a)
    while b != 0:
        a, b = b, a % b
    return a


def validasi_kunci(K, m):
    """Menolak kunci yang tidak memiliki invers modulo m."""
    d = determinan_2x2(K)
    if d == 0:
        raise ValueError("Matriks singular: det(K) = 0, sehingga K tidak memiliki invers.")
    if gcd(d, m) != 1:
        raise ValueError(
            f"det(K) = {d} dan gcd({d}, {m}) = {gcd(d, m)}, bukan 1. "
            f"Determinan tidak memiliki invers modulo {m}."
        )


# ---------- Algoritma 3.2: perkalian matriks modulo ----------

def kali_matriks_mod(A, B, m):
    """Menghitung (A x B) mod m, baris A dikali kolom B."""
    if len(A[0]) != len(B):
        raise ValueError("Ordo matriks tidak sesuai.")
    C = []
    for i in range(len(A)):
        baris = []
        for j in range(len(B[0])):
            total = 0
            for k in range(len(B)):
                total += A[i][k] * B[k][j]
            baris.append(total % m)
        C.append(baris)
    return C


# ---------- Algoritma 3.3: invers matriks modulo ----------

def invers_bilangan_mod(a, m):
    """Mencari x sehingga (a * x) mod m = 1."""
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    raise ValueError(f"{a} tidak memiliki invers modulo {m}.")


def invers_matriks_mod(K, m):
    """K^-1 = (det K)^-1 * [[d, -b], [-c, a]] mod m."""
    t = invers_bilangan_mod(determinan_2x2(K) % m, m)
    return [
        [(t * K[1][1]) % m, (-t * K[0][1]) % m],
        [(-t * K[1][0]) % m, (t * K[0][0]) % m],
    ]


# ---------- Algoritma 3.4: konversi teks, blok, dan simbol ----------

def teks_ke_blok(teks):
    """Mengubah teks menjadi blok [[x], [y]] dari byte UTF-8."""
    if teks == "":
        raise ValueError("Teks masih kosong.")
    if "\0" in teks:
        raise ValueError("Teks memuat karakter NUL yang tidak dapat diproses.")
    data = list(teks.encode("utf-8"))
    if len(data) % 2 == 1:
        data.append(0)
    return [[[data[i]], [data[i + 1]]] for i in range(0, len(data), 2)]


def blok_ke_teks(daftar_blok):
    """Menggabungkan blok, menghapus byte 0 di akhir, lalu membentuk teks."""
    data = [baris[0] for blok in daftar_blok for baris in blok]
    if data[-1] == 0:
        data.pop()
    try:
        return bytes(data).decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError(
            "Hasil dekripsi bukan teks yang sah. Kunci atau cipherteks kemungkinan salah."
        ) from None


def buat_tabel_simbol():
    """Membuat 256 simbol berbeda, satu simbol untuk setiap nilai byte."""
    simbol = []
    for b in range(256):
        if b <= 31:  # karakter kontrol
            simbol.append(chr(256 + b))
        elif 127 <= b <= 160:  # karakter kontrol dan spasi khusus
            simbol.append(chr(289 + b - 127))
        elif b == 173:  # tanda hubung yang tidak terlihat
            simbol.append(chr(323))
        else:  # karakter komputer biasa, termasuk spasi (32)
            simbol.append(chr(b))
    return simbol


SIMBOL = buat_tabel_simbol()
NILAI_SIMBOL = {simbol: nilai for nilai, simbol in enumerate(SIMBOL)}


def blok_ke_simbol(daftar_blok):
    return "".join(SIMBOL[baris[0]] for blok in daftar_blok for baris in blok)


def simbol_ke_blok(cipherteks):
    if cipherteks == "":
        raise ValueError("Cipherteks masih kosong.")
    for huruf in cipherteks:
        if huruf not in NILAI_SIMBOL:
            raise ValueError(f"Karakter {huruf!r} tidak terdapat dalam tabel simbol.")
    if len(cipherteks) % 2 == 1:
        raise ValueError(
            "Cipherteks tidak lengkap: jumlah simbol harus genap. "
            "Periksa apakah ada simbol atau spasi yang tidak ikut tersalin."
        )
    data = [NILAI_SIMBOL[huruf] for huruf in cipherteks]
    return [[[data[i]], [data[i + 1]]] for i in range(0, len(data), 2)]


# ---------- Enkripsi dan dekripsi ----------

def enkripsi(teks, K, m=MODULUS):
    """c = K p mod m untuk setiap blok. Mengembalikan (cipherteks, blok_p, blok_c)."""
    validasi_kunci(K, m)
    blok_p = teks_ke_blok(teks)
    blok_c = [kali_matriks_mod(K, p, m) for p in blok_p]
    return blok_ke_simbol(blok_c), blok_p, blok_c


def dekripsi(cipherteks, K, m=MODULUS):
    """p = K^-1 c mod m untuk setiap blok. Mengembalikan (teks, blok_c, blok_p)."""
    validasi_kunci(K, m)
    blok_c = simbol_ke_blok(cipherteks)
    K_invers = invers_matriks_mod(K, m)
    blok_p = [kali_matriks_mod(K_invers, c, m) for c in blok_c]
    return blok_ke_teks(blok_p), blok_c, blok_p
