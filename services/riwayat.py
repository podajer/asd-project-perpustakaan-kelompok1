"""
riwayat.py (services)
Modul Riwayat Peminjaman Buku — Tahap 2 (Addendum 2).

Mencatat setiap perubahan data buku (TAMBAH, PINJAM, KEMBALI, HAPUS) sebagai
satu node di dalam Doubly Linked List buatan sendiri. Setiap node menyimpan
satu dict "Riwayat" dengan 7 atribut wajib:
    no_urut, aksi, kode_buku, judul, nilai_lama, nilai_baru, waktu.

Struktur data in-memory adalah Linked List (bukan list bawaan Python), dengan
pointer head dan tail sehingga:
    - catat riwayat (R1) di akhir = O(1) berkat tail
    - tampil N terbaru (R4) langsung mundur dari tail lewat prev
"""

from datetime import datetime

from exceptions.custom_exceptions import (
    DataKosongError,
    InputTidakValidError,
    PerpustakaanError,
)

# Aksi yang boleh dicatat (UNDO dari Tahap 3, PINJAM_ANTREAN dari Tahap 4).
AKSI_VALID = ("TAMBAH", "PINJAM", "KEMBALI", "HAPUS", "UNDO", "PINJAM_ANTREAN")


# ---------------------------------------------------------------------------
# Struktur data: Node + Doubly Linked List buatan sendiri
# ---------------------------------------------------------------------------
class Node:
    """Satu simpul linked list yang menyimpan satu dict riwayat."""

    __slots__ = ("data", "prev", "next")

    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None


class LinkedListRiwayat:
    """
    Doubly Linked List untuk menyimpan riwayat transaksi.
    Menyimpan pointer head (catatan terlama) dan tail (catatan terbaru).
    """

    def __init__(self):
        self.head = None
        self.tail = None
        self.ukuran = 0

    def insert_akhir(self, data):
        """Menambah satu node di akhir list. O(1) karena memakai tail."""
        node = Node(data)
        if self.tail is None:
            self.head = node
            self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        self.ukuran += 1
        return node

    # --- kompatibilitas dengan kode lama (storage & test) ------------------
    def __len__(self):
        return self.ukuran

    def __iter__(self):
        """Traversal maju dari head ke ujung (untuk penyimpanan/kompatibilitas)."""
        node = self.head
        while node is not None:
            yield node.data
            node = node.next

    def __getitem__(self, index):
        """Akses per indeks (0 = terlama) untuk kompatibilitas test lama."""
        if index < 0:
            index += self.ukuran
        if index < 0 or index >= self.ukuran:
            raise IndexError("indeks riwayat di luar jangkauan")
        node = self.head
        for _ in range(index):
            node = node.next
        return node.data

    def clear(self):
        """Mengosongkan seluruh list (dipakai saat inisialisasi awal)."""
        self.head = None
        self.tail = None
        self.ukuran = 0

    def extend(self, daftar_dict):
        """Menambah banyak catatan dari data tersimpan (file JSON)."""
        for item in daftar_dict:
            self.insert_akhir(_normalisasi(item, self.ukuran + 1))

    def to_list(self):
        """Menyalin ke list HANYA untuk serialisasi berkas JSON, bukan tampilan."""
        return [data for data in self]

    def iter_terbalik(self):
        """Traversal mundur dari tail ke head lewat prev (untuk R4)."""
        node = self.tail
        while node is not None:
            yield node.data
            node = node.prev


# Sumber data tunggal: satu instance linked list untuk seluruh aplikasi.
daftar_riwayat = LinkedListRiwayat()
# Alias lama agar modul lain (main.py lama, storage) tetap berjalan.
riwayat_transaksi = daftar_riwayat


def _normalisasi(item, no_urut):
    """Melengkapi catatan lama (format Tahap 1) agar punya 7 atribut wajib."""
    return {
        "no_urut": item.get("no_urut", no_urut),
        "aksi": str(item.get("aksi", "-")).upper(),
        "kode_buku": item.get("kode_buku", "-"),
        "judul": item.get("judul", "-"),
        "nilai_lama": item.get("nilai_lama", "-"),
        "nilai_baru": item.get("nilai_baru", "-"),
        "waktu": item.get("waktu", "-"),
        "aksi_dibatalkan": item.get("aksi_dibatalkan", "-"),
    }


# ---------------------------------------------------------------------------
# R1: Catat riwayat otomatis (satu fungsi, dipanggil dari fitur Tahap 1)
# ---------------------------------------------------------------------------
def catat_riwayat(
    aksi,
    kode_buku,
    judul,
    nilai_lama="-",
    nilai_baru="-",
    peminjam=None,
    aksi_dibatalkan="-",
    keterangan=None,
):
    """
    Mencatat satu catatan riwayat sebagai node baru di akhir linked list.
    Dipanggil otomatis oleh F1 (TAMBAH), F4 (PINJAM/KEMBALI), F6 (HAPUS),
    dan oleh Undo (UNDO, dengan aksi_dibatalkan).
    Atribut tambahan 'peminjam' (opsional) disimpan untuk kompatibilitas Tahap 1.
    """
    aksi = str(aksi).upper()
    if aksi not in AKSI_VALID:
        raise InputTidakValidError("aksi riwayat '{}' tidak dikenal".format(aksi))

    catatan = {
        "no_urut": daftar_riwayat.ukuran + 1,
        "aksi": aksi,
        "kode_buku": kode_buku,
        "judul": judul,
        "nilai_lama": nilai_lama if nilai_lama else "-",
        "nilai_baru": nilai_baru if nilai_baru else "-",
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "aksi_dibatalkan": aksi_dibatalkan if aksi_dibatalkan else "-",
    }
    if peminjam is not None:
        catatan["peminjam"] = peminjam
    if keterangan is not None:
        catatan["keterangan"] = keterangan
    daftar_riwayat.insert_akhir(catatan)

    # Simpan ke berkas agar konsisten dengan persistensi Tahap 1.
    # (Linked list tetap sumber data di memori; serialisasi hanya untuk file.)
    try:
        from services.storage import sinkronkan_riwayat

        sinkronkan_riwayat(daftar_riwayat.to_list())
    except Exception:
        pass
    return catatan


# ---------------------------------------------------------------------------
# Helper tampilan tabel (dipakai R2, R3, R4)
# ---------------------------------------------------------------------------
def _label_aksi(catatan):
    """Label kolom Aksi: catatan UNDO ditampilkan sebagai "UNDO (PINJAM)"."""
    aksi = catatan["aksi"]
    dibatalkan = catatan.get("aksi_dibatalkan", "-")
    if aksi == "UNDO" and dibatalkan and dibatalkan != "-":
        return "UNDO ({})".format(dibatalkan)
    return aksi


def _cetak_tabel(daftar_catatan):
    kolom = ["No", "Waktu", "Aksi", "Kode", "Judul Buku", "Nilai Lama", "Nilai Baru"]
    baris = [
        [
            str(c["no_urut"]),
            str(c["waktu"]),
            _label_aksi(c),
            str(c["kode_buku"]),
            str(c["judul"]),
            str(c["nilai_lama"]),
            str(c["nilai_baru"]),
        ]
        for c in daftar_catatan
    ]

    lebar = [len(k) for k in kolom]
    for b in baris:
        for i, val in enumerate(b):
            lebar[i] = max(lebar[i], len(val))

    garis = "+" + "+".join("-" * (w + 2) for w in lebar) + "+"

    def fmt(isi):
        return "| " + " | ".join(sel.ljust(lebar[i]) for i, sel in enumerate(isi)) + " |"

    print(garis)
    print(fmt(kolom))
    print(garis)
    for b in baris:
        print(fmt(b))
    print(garis)


def _ringkasan_aksi():
    hitung = {aksi: 0 for aksi in AKSI_VALID}
    for c in daftar_riwayat:
        if c["aksi"] in hitung:
            hitung[c["aksi"]] += 1
    total = sum(hitung.values())
    print(
        "Ringkasan: TAMBAH {} | PINJAM {} | KEMBALI {} | HAPUS {} | UNDO {} | "
        "PINJAM_ANTREAN {} | Total {}".format(
            hitung["TAMBAH"],
            hitung["PINJAM"],
            hitung["KEMBALI"],
            hitung["HAPUS"],
            hitung["UNDO"],
            hitung["PINJAM_ANTREAN"],
            total,
        )
    )


# ---------------------------------------------------------------------------
# R2: Tampilkan seluruh riwayat (terlama -> terbaru)
# ---------------------------------------------------------------------------
def tampilkan_riwayat():
    """Menampilkan semua catatan dari head ke tail plus ringkasan per aksi."""
    if daftar_riwayat.ukuran == 0:
        raise PerpustakaanError("Belum ada riwayat.")

    print("\n=== RIWAYAT PERPUSTAKAAN ===")
    _cetak_tabel(list(daftar_riwayat))  # salinan sekali pakai untuk format tabel
    _ringkasan_aksi()


# ---------------------------------------------------------------------------
# R3: Tampilkan riwayat per buku (exact match kode)
# ---------------------------------------------------------------------------
def tampilkan_riwayat_buku(kode):
    """Menampilkan seluruh jejak satu buku berdasarkan kode (exact match)."""
    kode = kode.strip()
    if not kode:
        raise DataKosongError("kode buku")

    hasil = [c for c in daftar_riwayat if c["kode_buku"] == kode]
    if not hasil:
        raise PerpustakaanError(
            "Tidak ada riwayat untuk buku dengan kode '{}'.".format(kode)
        )

    print("\n=== RIWAYAT BUKU {} ===".format(kode))
    _cetak_tabel(hasil)
    print("Menampilkan {} riwayat untuk buku {}.".format(len(hasil), kode))


# ---------------------------------------------------------------------------
# R4: Tampilkan N riwayat terbaru (terbaru -> terlama, lewat tail.prev)
# ---------------------------------------------------------------------------
def tampilkan_riwayat_terbaru(n):
    """Menampilkan N catatan terakhir, urut dari yang paling baru."""
    try:
        n = int(str(n).strip())
    except (TypeError, ValueError):
        raise InputTidakValidError("jumlah riwayat harus berupa angka bulat lebih dari 0")
    if n <= 0:
        raise InputTidakValidError("jumlah riwayat harus berupa angka bulat lebih dari 0")

    if daftar_riwayat.ukuran == 0:
        raise PerpustakaanError("Belum ada riwayat.")

    hasil = []
    for catatan in daftar_riwayat.iter_terbalik():
        hasil.append(catatan)
        if len(hasil) >= n:
            break

    print("\n=== {} RIWAYAT TERBARU ===".format(len(hasil)))
    _cetak_tabel(hasil)
    print("Menampilkan {} riwayat terbaru.".format(len(hasil)))


# ---------------------------------------------------------------------------
# Kompatibilitas dengan modul lama (Tahap 1: catat_transaksi & menu 15)
# ---------------------------------------------------------------------------
def catat_transaksi(kode_buku, judul, aksi, peminjam="Umum"):
    """
    Pembungkus lama untuk catat_riwayat(). Arah nilai diturunkan dari aksi
    (PINJAM: Tersedia->Dipinjam, KEMBALI: Dipinjam->Tersedia). Parameter
    peminjam tidak dipakai karena tidak termasuk 7 atribut wajib Addendum 2.
    """
    aksi = aksi.upper()
    if aksi == "PINJAM":
        nilai_lama, nilai_baru = "Tersedia", "Dipinjam"
    elif aksi == "KEMBALI":
        nilai_lama, nilai_baru = "Dipinjam", "Tersedia"
    else:
        nilai_lama, nilai_baru = "-", "-"
    return catat_riwayat(aksi, kode_buku, judul, nilai_lama, nilai_baru, peminjam=peminjam)


def catat_pinjam_antrean(kode_buku, judul, nama_pemesan):
    """
    Mencatat aksi PINJAM_ANTREAN (Tahap 4 / Q5): buku dipinjamkan kepada
    pemesan terdepan dari antrean. Nilai berubah Tersedia -> Dipinjam.
    Nama pemesan disimpan sebagai atribut tambahan 'keterangan'.
    """
    return catat_riwayat(
        "PINJAM_ANTREAN",
        kode_buku,
        judul,
        "Tersedia",
        "Dipinjam",
        keterangan=nama_pemesan,
    )


def bersihkan_riwayat():
    """Mengosongkan riwayat (dipakai saat testing)."""
    daftar_riwayat.clear()
    try:
        from services.storage import sinkronkan_riwayat

        sinkronkan_riwayat([])
    except Exception:
        pass


def tampilkan_riwayat_transaksi():
    """Alias lama untuk menu 15: tampilkan seluruh riwayat."""
    tampilkan_riwayat()


# ---------------------------------------------------------------------------
# Wrapper menu CLI (dipanggil dari main.py, menu 17/18/19)
# ---------------------------------------------------------------------------
def menu_riwayat_buku():
    """Menu R3: minta kode buku lalu tampilkan riwayatnya."""
    tampilkan_riwayat_buku(input("Masukkan kode buku: "))


def menu_riwayat_terbaru():
    """Menu R4: minta N lalu tampilkan N riwayat terbaru."""
    tampilkan_riwayat_terbaru(input("Jumlah riwayat terbaru (N): "))
