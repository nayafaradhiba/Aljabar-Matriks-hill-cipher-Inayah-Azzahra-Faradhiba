"""Antarmuka web Hill Cipher. Jalankan dengan: streamlit run app.py"""

from fractions import Fraction
from pathlib import Path

import streamlit as st

import eksplorasi as eks
import hill_cipher as hc

M = hc.MODULUS
KUNCI_KOSONG = [[None, None], [None, None]]
KUNCI_CONTOH = [[4, 1], [3, 2]]  # hanya untuk menu Eksplorasi


# ---------- Alat bantu tampilan ----------

def angka(x):
    """Menulis bilangan untuk rumus LaTeX, dengan koma desimal."""
    if isinstance(x, Fraction):
        if x.denominator == 1:
            return str(x.numerator)
        tanda = "-" if x < 0 else ""
        return rf"{tanda}\tfrac{{{abs(x.numerator)}}}{{{x.denominator}}}"
    if isinstance(x, float):
        return f"{x:.4f}".replace(".", "{,}")
    return str(x)


def desimal(x):
    return f"{float(x):.4f}".rstrip("0").rstrip(".").replace(".", ",")


def matriks(A, garis=None):
    """Menulis matriks dalam LaTeX. garis = jumlah kolom di kiri garis pemisah."""
    kolom = len(A[0])
    susunan = "r" * kolom if garis is None else "r" * garis + "|" + "r" * (kolom - garis)
    ada_pecahan = any(isinstance(x, Fraction) and x.denominator != 1 for b in A for x in b)
    ganti_baris = r" \\[6pt] " if ada_pecahan else r" \\ "  # jarak agar pecahan tidak bertumpuk
    isi = ganti_baris.join(" & ".join(angka(x) for x in baris) for baris in A)
    return rf"\left[\begin{{array}}{{{susunan}}}{isi}\end{{array}}\right]"


def vektor(v):
    return matriks([[x] for x in v])


def pasangan(blok):
    return f"({blok[0][0]}, {blok[1][0]})"


def nama_byte(b):
    if b == 0:
        return "byte 0"
    if b == 32:
        return "spasi"
    return chr(b) if 33 <= b <= 126 else f"byte {b}"


def gabung_blok(daftar_blok):
    """Menyusun n blok 2x1 menjadi satu matriks 2xn."""
    return [[blok[i][0] for blok in daftar_blok] for i in range(2)]


def tampilkan_langkah(langkah, garis):
    for nomor, (keterangan, isi) in enumerate(langkah):
        kiri, kanan = st.columns([2, 3], vertical_alignment="center")
        kiri.write(keterangan if nomor == 0 else f"{nomor}. {keterangan}")
        kanan.latex(matriks(isi, garis))


# ---------- Bagian yang dipakai beberapa menu ----------

def ingat(kunci_widget, nilai_awal):
    """Menjaga isi masukan suatu menu ketika pengguna berpindah menu lalu kembali."""
    if kunci_widget not in st.session_state:
        st.session_state[kunci_widget] = st.session_state.get(f"isi_{kunci_widget}", nilai_awal)


def masukan_kunci(menu, awal=KUNCI_KOSONG):
    st.markdown("**Matriks kunci K (2×2)**")
    K = []
    for i in range(2):
        baris = []
        wadah = st.container(horizontal=True)  # tetap 2x2 pada layar ponsel
        for j in range(2):
            widget = f"{menu}_k{i}{j}"
            ingat(widget, awal[i][j])
            nilai = wadah.number_input(
                f"k{i + 1}{j + 1}", value=None, step=1, format="%d", key=widget,
                placeholder=f"k{i + 1}{j + 1}",
                label_visibility="collapsed", width=125,
            )
            st.session_state[f"isi_{widget}"] = nilai
            baris.append(nilai)
        K.append(baris)
    return K


def kunci_lengkap(K):
    """Menampilkan petunjuk jika masih ada elemen kunci yang kosong."""
    if any(elemen is None for baris in K for elemen in baris):
        st.info("Isi keempat elemen matriks kunci dengan bilangan bulat.")
        return False
    return True


def status_kunci(K):
    """Menampilkan hasil validasi kunci. Mengembalikan True jika kunci valid."""
    if not kunci_lengkap(K):
        return False
    d = hc.determinan_2x2(K)
    try:
        hc.validasi_kunci(K, M)
    except ValueError as kesalahan:
        st.error(f"Kunci ditolak. {kesalahan}")
        with st.expander("Mengapa kunci ini ditolak?"):
            st.latex(rf"\det(K) = ({K[0][0]})({K[1][1]}) - ({K[0][1]})({K[1][0]}) = {d}")
            if d != 0:
                st.write(
                    f"Pada bilangan real, det(K) ≠ 0 sudah cukup agar K memiliki invers. "
                    f"Pada modulo {M}, pembagian diganti dengan perkalian invers, dan "
                    f"{d} tidak memiliki invers karena berbagi faktor 2 dengan {M}."
                )
            nol = eks.spl_mod(K, (0, 0), M)
            lain = nol[1]
            st.write(
                f"Akibatnya, blok (0, 0) dan blok {lain} sama-sama berubah menjadi (0, 0) "
                f"setelah dienkripsi. Penerima tidak dapat mengetahui blok yang asli."
            )
        return False
    st.success(f"Kunci valid: det(K) = {d}, gcd({d}, {M}) = 1")
    return True


def rincian_kunci(K):
    d = hc.determinan_2x2(K)
    t = hc.invers_bilangan_mod(d % M, M)
    (a, b), (c, e) = K
    st.latex(rf"\det(K) = ({a})({e}) - ({b})({c}) = {d}")
    st.latex(rf"{d} \times {t} = {d * t} \equiv 1 \pmod{{{M}}} \;\Rightarrow\; (\det K)^{{-1}} = {t}")
    st.latex(
        rf"K^{{-1}} \equiv {t}\,{matriks([[e, -b], [-c, a]])} "
        rf"\equiv {matriks(hc.invers_matriks_mod(K, M))} \pmod{{{M}}}"
    )


def rincian_blok(A, nama_matriks, masuk, keluar, tabel, menu):
    """Tabel semua blok, perhitungan satu blok, dan bentuk matriks lengkap."""
    st.markdown("**Langkah perhitungan**")
    st.dataframe(tabel, hide_index=True, width="stretch")

    nomor = 1
    if len(masuk) > 1:
        nomor = st.number_input(
            f"Lihat perhitungan blok ke- (1 sampai {len(masuk)})",
            1, len(masuk), 1, key=f"{menu}_blok",
        )
    x, y = masuk[nomor - 1], keluar[nomor - 1]
    mentah = eks.kali_matriks(A, x)
    for i in range(2):
        st.latex(
            rf"({A[i][0]})({x[0][0]}) + ({A[i][1]})({x[1][0]}) = {mentah[i][0]} "
            rf"\equiv {y[i][0]} \pmod{{{M}}}"
        )

    n = len(masuk)
    batas = min(n, 6)
    huruf_masuk, huruf_keluar = ("P", "C") if menu == "enkripsi" else ("C", "P")
    st.markdown(f"**Sebagai satu perkalian matriks:** ordo (2×2)(2×{n}) = 2×{n}")
    st.latex(
        rf"\begin{{aligned}}{huruf_keluar} &= {nama_matriks}{huruf_masuk} \bmod {M} \\ "
        rf"&= {matriks(A)}{matriks(gabung_blok(masuk[:batas]))} \bmod {M} \\ "
        rf"&= {matriks(gabung_blok(keluar[:batas]))}\end{{aligned}}"
    )
    if n > batas:
        st.caption(f"Rumus di atas menampilkan {batas} blok pertama dari {n} blok.")


# ---------- Menu Enkripsi dan Dekripsi ----------

def menu_enkripsi():
    kiri, kanan = st.columns([3, 2])
    with kiri:
        ingat("enkripsi_teks", "")
        teks = st.text_area(
            "**Plainteks**", key="enkripsi_teks", height=120, placeholder="Tulis pesan di sini"
        )
        st.session_state.isi_enkripsi_teks = teks
    with kanan:
        K = masukan_kunci("enkripsi")

    valid = status_kunci(K)
    if st.button("Enkripsi", type="primary", disabled=not valid):
        st.session_state.hasil_enkripsi = (teks, K)
    # Hasil disembunyikan jika teks atau kunci sudah diubah sejak tombol ditekan.
    if not valid or st.session_state.get("hasil_enkripsi") != (teks, K):
        return

    try:
        cipherteks, blok_p, blok_c = hc.enkripsi(teks, K)
    except ValueError as kesalahan:
        st.error(str(kesalahan))
        return

    st.markdown("**Cipherteks (simbol)**")
    st.code(cipherteks, language=None, wrap_lines=True)
    st.caption("Salin dengan tombol di kanan kotak. Jangan diketik ulang karena beberapa simbol mirip.")

    if " " in cipherteks:
        st.warning(
            "Cipherteks ini memuat spasi. Gunakan tombol salin agar spasi di awal, "
            "di akhir, atau yang berurutan tidak hilang."
        )

    tabel = [
        {
            "Blok": i + 1,
            "Karakter": f"{nama_byte(p[0][0])} | {nama_byte(p[1][0])}",
            "Vektor p": pasangan(p),
            "K·p": pasangan(eks.kali_matriks(K, p)),
            f"K·p mod {M}": pasangan(c),
            "Simbol": hc.blok_ke_simbol([c]),
        }
        for i, (p, c) in enumerate(zip(blok_p, blok_c))
    ]
    rincian_blok(K, "K", blok_p, blok_c, tabel, "enkripsi")
    if blok_p[-1][1][0] == 0:
        st.caption("Jumlah byte ganjil, sehingga satu byte 0 ditambahkan pada akhir pesan.")
    with st.expander("Determinan dan invers kunci"):
        rincian_kunci(K)


def menu_dekripsi():
    kiri, kanan = st.columns([3, 2])
    with kiri:
        ingat("dekripsi_teks", "")
        cipherteks = st.text_area(
            "**Cipherteks (simbol)**", key="dekripsi_teks", height=120,
            placeholder="Tulis atau tempel cipherteks di sini",
        )
        st.session_state.isi_dekripsi_teks = cipherteks
        cipherteks = cipherteks.strip("\r\n")  # spasi tidak dibuang karena dapat berupa data
    with kanan:
        K = masukan_kunci("dekripsi")

    valid = status_kunci(K)
    if st.button("Dekripsi", type="primary", disabled=not valid):
        st.session_state.hasil_dekripsi = (cipherteks, K)
    if not valid or st.session_state.get("hasil_dekripsi") != (cipherteks, K):
        return

    try:
        teks, blok_c, blok_p = hc.dekripsi(cipherteks, K)
    except ValueError as kesalahan:
        st.error(str(kesalahan))
        return

    st.markdown("**Plainteks**")
    st.code(teks, language=None, wrap_lines=True)

    K_invers = hc.invers_matriks_mod(K, M)
    tabel = [
        {
            "Blok": i + 1,
            "Simbol": hc.blok_ke_simbol([c]),
            "Vektor c": pasangan(c),
            "K⁻¹·c": pasangan(eks.kali_matriks(K_invers, c)),
            f"K⁻¹·c mod {M}": pasangan(p),
            "Karakter": f"{nama_byte(p[0][0])} | {nama_byte(p[1][0])}",
        }
        for i, (c, p) in enumerate(zip(blok_c, blok_p))
    ]
    rincian_blok(K_invers, "K^{-1}", blok_c, blok_p, tabel, "dekripsi")
    if blok_p[-1][1][0] == 0:
        st.caption("Byte terakhir bernilai 0, sehingga dihapus dari hasil.")
    with st.expander("Determinan dan invers kunci", expanded=True):
        rincian_kunci(K)


# ---------- Menu Eksplorasi ----------

def panel_dasar(K):
    st.write("K berordo 2×2, yaitu 2 baris dan 2 kolom.")
    st.latex(
        rf"K = {matriks(K)}, \quad k_{{11}}={K[0][0]},\; k_{{12}}={K[0][1]},\; "
        rf"k_{{21}}={K[1][0]},\; k_{{22}}={K[1][1]}"
    )
    st.write("Transpose menukar baris dengan kolom:")
    st.latex(rf"K^T = {matriks(eks.transpose(K))}")
    identitas = [[1, 0], [0, 1]]
    st.write("Penjumlahan dengan matriks identitas:")
    st.latex(rf"K + I = {matriks(K)} + {matriks(identitas)} = {matriks(eks.tambah(K, identitas))}")
    s = st.number_input("Skalar", value=2, step=1)
    st.latex(rf"{s}K = {matriks(eks.kali_skalar(s, K))}")
    st.write("Perkalian matriks K dengan K:")
    st.latex(rf"K^2 = {matriks(K)}{matriks(K)} = {matriks(eks.kali_matriks(K, K))}")


def panel_obe(K):
    gabungan = [K[0] + [1, 0], K[1] + [0, 1]]
    st.write("Invers dicari dengan mengubah [K | I] menjadi [I | K⁻¹].")
    st.markdown("**Pada bilangan real**")
    langkah, pivot = eks.obe(gabungan, 2)
    tampilkan_langkah(langkah, 2)
    if pivot < 2:
        st.warning("Bagian kiri tidak dapat menjadi matriks identitas, sehingga K tidak memiliki invers real.")
    st.markdown(f"**Pada modulo {M}**")
    if hc.gcd(hc.determinan_2x2(K), M) != 1:
        st.warning(f"K tidak memiliki invers modulo {M} karena det(K) genap.")
        return
    langkah, _ = eks.obe(gabungan, 2, M)
    tampilkan_langkah(langkah, 2)
    st.info(
        f"Bedanya: pada bilangan real baris dibagi dengan pivot. Pada modulo {M} "
        "pembagian diganti dengan perkalian invers pivot, sehingga hasilnya selalu bilangan bulat."
    )


def panel_spl(K):
    st.write("Mencari p dari K·p = c sama dengan menyelesaikan dua persamaan linier.")
    kolom = st.columns(2)
    c1 = kolom[0].number_input("c₁", 0, M - 1, 129)
    c2 = kolom[1].number_input("c₂", 0, M - 1, 154)
    st.latex(
        rf"{matriks(K)}\begin{{bmatrix}}p_1\\p_2\end{{bmatrix}} = {vektor((c1, c2))}"
    )

    st.markdown("**Pada bilangan real**")
    jenis, solusi, langkah = eks.spl_real(K, (c1, c2))
    tampilkan_langkah(langkah, 2)
    if jenis == "tunggal":
        st.success(f"Satu solusi: p₁ = {desimal(solusi[0])} dan p₂ = {desimal(solusi[1])}")
    elif jenis == "tak hingga":
        st.info("Tak hingga banyak solusi.")
    else:
        st.warning("Tidak ada solusi.")

    st.markdown(f"**Pada modulo {M}**")
    semua = eks.spl_mod(K, (c1, c2), M)
    if len(semua) == 1:
        p = semua[0]
        st.success(f"Satu solusi: p₁ = {p[0]} dan p₂ = {p[1]}")
        st.text(f"Sebagai karakter: {nama_byte(p[0])} | {nama_byte(p[1])}")
    elif semua:
        contoh = ", ".join(str(p) for p in semua[:4])
        st.info(f"{len(semua)} solusi, misalnya {contoh}. Blok asli tidak dapat ditentukan.")
    else:
        st.warning("Tidak ada solusi.")
    st.caption(f"Jumlah solusi modulo {M} selalu berhingga karena hanya ada {M}×{M} kemungkinan blok.")


def panel_ruang_vektor(K):
    kolom = st.columns(2)
    p1 = kolom[0].number_input("p₁", 0, M - 1, 105)
    p2 = kolom[1].number_input("p₂", 0, M - 1, 44)
    k1, k2 = (K[0][0], K[1][0]), (K[0][1], K[1][1])
    hasil = eks.kali_matriks(K, [[p1], [p2]])
    st.write("K·p adalah kombinasi linier kolom-kolom K:")
    st.latex(
        rf"K\mathbf{{p}} = {p1}{vektor(k1)} + {p2}{vektor(k2)} = {matriks(hasil)} "
        rf"\equiv {matriks(hc.kali_matriks_mod(K, [[p1], [p2]], M))} \pmod{{{M}}}"
    )
    if hc.determinan_2x2(K) != 0:
        st.success("Kedua kolom K bebas linier pada bilangan real, sehingga span-nya seluruh bidang R².")
    else:
        st.warning("Kedua kolom K bergantung linier, sehingga span-nya tidak memenuhi bidang R².")
    st.info(
        f"Catatan: himpunan bilangan modulo {M} bukan lapangan karena {M} bukan bilangan prima. "
        f"Contohnya, 2 × 128 ≡ 0 (mod {M}), padahal 2 dan 128 bukan nol. "
        "Karena itu, blok pesan secara tepat membentuk modul, bukan ruang vektor."
    )


def panel_eigen(K):
    trace, d = K[0][0] + K[1][1], hc.determinan_2x2(K)
    st.write("Nilai eigen dihitung pada bilangan real dan tidak dipakai dalam enkripsi.")
    st.latex(rf"\lambda^2 - ({trace})\lambda + ({d}) = 0")
    diskriminan, daftar = eks.eigen_2x2(K)
    st.latex(rf"D = ({trace})^2 - 4({d}) = {diskriminan}")
    if not daftar:
        st.warning("D negatif, sehingga K tidak memiliki nilai eigen real.")
        return
    for i, (lam, v) in enumerate(daftar, 1):
        Kv = [baris[0] for baris in eks.kali_matriks(K, [[v[0]], [v[1]]])]
        lam_v = [lam * v[0], lam * v[1]]
        hubung = "=" if isinstance(lam, Fraction) else r"\approx"
        st.latex(rf"\lambda_{i} {hubung} {angka(lam)}, \quad \mathbf{{v}}_{i} {hubung} {vektor(v)}")
        st.latex(
            rf"K\mathbf{{v}}_{i} {hubung} {vektor(Kv)}, \quad "
            rf"\lambda_{i}\mathbf{{v}}_{i} {hubung} {vektor(lam_v)}"
        )
        skala = max(1, *(abs(x) for x in Kv))
        if all(abs(x - y) <= 1e-9 * skala for x, y in zip(Kv, lam_v)):
            st.success(f"K·v = λ·v terpenuhi untuk λ{i}.")
        else:
            st.error(f"K·v dan λ·v berbeda untuk λ{i}.")


def panel_transformasi(K):
    st.write("Enkripsi memetakan setiap blok p ke K·p mod 256. Pemetaan baliknya memakai K⁻¹.")
    kolom = st.columns(4)
    u = [[kolom[0].number_input("u₁", 0, M - 1, 72)], [kolom[1].number_input("u₂", 0, M - 1, 97)]]
    v = [[kolom[2].number_input("v₁", 0, M - 1, 105)], [kolom[3].number_input("v₂", 0, M - 1, 44)]]
    Tu, Tv = hc.kali_matriks_mod(K, u, M), hc.kali_matriks_mod(K, v, M)

    st.markdown("**Sebelum dan sesudah transformasi**")
    st.latex(
        rf"\mathbf{{u}} = {matriks(u)} \to {matriks(Tu)}, \qquad "
        rf"\mathbf{{v}} = {matriks(v)} \to {matriks(Tv)}"
    )
    if hc.gcd(hc.determinan_2x2(K), M) == 1:
        balik = hc.kali_matriks_mod(hc.invers_matriks_mod(K, M), Tu, M)
        st.latex(rf"K^{{-1}}{matriks(Tu)} \equiv {matriks(balik)} = \mathbf{{u}} \pmod{{{M}}}")
    else:
        st.warning(f"Pemetaan balik tidak ada karena K tidak memiliki invers modulo {M}.")

    st.markdown("**Uji sifat linier T(u + v) = T(u) + T(v)**")
    kiri = hc.kali_matriks_mod(K, eks.tambah(u, v), M)
    kanan = [[x % M for x in baris] for baris in eks.tambah(Tu, Tv)]
    st.latex(rf"T(\mathbf{{u}}+\mathbf{{v}}) \equiv {matriks(kiri)}, \quad T(\mathbf{{u}})+T(\mathbf{{v}}) \equiv {matriks(kanan)} \pmod{{{M}}}")
    if kiri == kanan:
        st.success("Kedua hasil sama, sehingga sifat penjumlahan terpenuhi untuk u dan v ini.")


def menu_eksplorasi():
    kiri, kanan = st.columns([3, 2])
    with kiri:
        st.markdown("**Panel eksplorasi matriks kunci**")
        st.write(
            "Perhitungan di menu ini adalah materi pendamping dan tidak ikut menentukan "
            "hasil enkripsi. Kunci yang tidak valid tetap boleh dicoba di sini."
        )
    with kanan:
        K = masukan_kunci("eksplorasi", KUNCI_CONTOH)
    if not kunci_lengkap(K):
        return
    panel = {
        "Dasar matriks": panel_dasar,
        "OBE": panel_obe,
        "SPL": panel_spl,
        "Ruang vektor": panel_ruang_vektor,
        "Nilai eigen": panel_eigen,
        "Transformasi": panel_transformasi,
    }
    for tab, tampilkan in zip(st.tabs(list(panel)), panel.values()):
        with tab:
            tampilkan(K)


# ---------- Halaman utama ----------

st.set_page_config(page_title="Aplikasi Hill Cipher", page_icon="🔐")
st.html(Path(__file__).parent / "gaya.css")
with st.container(key="judul"):
    st.title("Aplikasi Hill Cipher", anchor=False)
    st.write("Enkripsi dan dekripsi pesan teks dengan matriks kunci 2×2 modulo 256")

MENU = {"Enkripsi": menu_enkripsi, "Dekripsi": menu_dekripsi, "Eksplorasi": menu_eksplorasi}
pilihan = st.radio("Menu", list(MENU), horizontal=True, label_visibility="collapsed", key="menu")
MENU[pilihan]()

st.divider()
st.caption("Aplikasi pembelajaran Aljabar Matriks. Jangan dipakai untuk melindungi data rahasia.")
