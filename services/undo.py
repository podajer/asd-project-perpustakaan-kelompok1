"""
undo.py (services)
Modul Undo Aksi — Tahap 3 (Addendum 3).

Berisi:
    - class Stack buatan sendiri: push, pop, peek, is_empty, size (LIFO)
    - stack_undo: satu instance Stack untuk seluruh aplikasi (hanya di memori)
    - rekam_undo(): satu fungsi perekam, dipanggil F1, F4, dan F6
    - undo_terakhir(): membatalkan aksi teratas lalu mencatatnya ke riwayat
    - lihat_aksi_terakhir(): melihat aksi teratas tanpa membatalkannya

Undo tidak pernah memanggil F1/F4/F6 secara langsung. Ia memakai fungsi inti
yang hanya mengubah data (tanpa pencatatan riwayat dan tanpa rekam undo),
sehingga stack tidak bertambah dan Undo tidak bisa berulang tanpa henti.
"""

from exceptions.custom_exceptions import PerpustakaanError


# ---------------------------------------------------------------------------
# U1: Stack buatan sendiri (LIFO)
# ---------------------------------------------------------------------------
class Stack:
    """Stack sederhana berbasis list, hanya diakses lewat lima operasi."""

    def __init__(self):
        self._items = []

    def push(self, item):
        """Menaruh satu item di atas stack."""
        self._items.append(item)
        return item

    def pop(self):
        """Mengambil item teratas; mengembalikan None (tidak crash) jika kosong."""
        if self.is_empty():
            return None
        return self._items.pop()

    def peek(self):
        """Melihat item teratas tanpa mengeluarkannya; None jika kosong."""
        if self.is_empty():
            return None
        return self._items[-1]

    def is_empty(self):
        """True jika stack tidak berisi item."""
        return not self._items

    def size(self):
        """Jumlah item di dalam stack."""
        return len(self._items)


# Sumber tunggal stack undo untuk seluruh aplikasi (hilang saat program ditutup).
stack_undo = Stack()


def bersihkan_undo():
    """Mengosongkan stack undo (dipakai saat pengujian)."""
    while not stack_undo.is_empty():
        stack_undo.pop()


# ---------------------------------------------------------------------------
# U2: Rekam aksi otomatis (satu fungsi, tanpa duplikasi di tiap fitur)
# ---------------------------------------------------------------------------
def rekam_undo(aksi, kode_buku, data_pulih, posisi=None, judul="-", ringkasan="-"):
    """
    Merekam satu aksi yang berhasil mengubah data ke stack undo.

    aksi        : TAMBAH, PINJAM, KEMBALI, atau HAPUS
    kode_buku   : kode buku yang terkait
    data_pulih  : "-" (TAMBAH), status lama (PINJAM/KEMBALI), atau salinan dict buku (HAPUS)
    posisi      : indeks sebelum dihapus, hanya untuk HAPUS
    judul       : judul buku, hanya untuk pesan Undo
    ringkasan   : "Genre; Tahun", dipakai riwayat saat Undo TAMBAH/HAPUS
    """
    entri = {
        "aksi": aksi,
        "kode_buku": kode_buku,
        "data_pulih": data_pulih,
        "judul": judul,
        "ringkasan": ringkasan,
    }
    if posisi is not None:
        entri["posisi"] = posisi
    stack_undo.push(entri)
    return entri


# ---------------------------------------------------------------------------
# U3: Undo aksi terakhir
# ---------------------------------------------------------------------------
def _ubah_status_inti(buku, status_baru):
    """Mengubah status buku tanpa mencatat riwayat maupun antrean undo."""
    from services.status import set_status_buku

    return set_status_buku(buku, status_baru)


def _catat_riwayat_undo(entri, nilai_lama, nilai_baru):
    """Mencatat satu catatan UNDO di riwayat (U4), tanpa menyentuh stack."""
    from services.riwayat import catat_riwayat

    return catat_riwayat(
        "UNDO",
        entri["kode_buku"],
        entri.get("judul", "-"),
        nilai_lama,
        nilai_baru,
        aksi_dibatalkan=entri["aksi"],
    )


def undo_terakhir():
    """
    Membatalkan satu aksi teratas pada stack undo (LIFO).
    Mengembalikan True jika ada aksi yang dibatalkan, False jika stack kosong.
    """
    if stack_undo.is_empty():
        print("Tidak ada aksi yang bisa dibatalkan.")
        return False

    entri = stack_undo.pop()
    aksi = entri["aksi"]
    kode = entri["kode_buku"]
    judul = entri.get("judul", "-")

    if aksi == "TAMBAH":
        from services.hapus import hapus_buku_inti
        from services.perpustakaan import cari_buku_by_kode

        buku = cari_buku_by_kode(kode)
        if buku is None:
            raise PerpustakaanError("Undo gagal: buku '{}' tidak ada di koleksi.".format(kode))
        hapus_buku_inti(buku)
        print("Undo berhasil: penambahan buku '{}' dibatalkan.".format(judul))
        _catat_riwayat_undo(entri, entri.get("ringkasan", "-"), "-")

    elif aksi in ("PINJAM", "KEMBALI"):
        from services.perpustakaan import cari_buku_by_kode

        buku = cari_buku_by_kode(kode)
        if buku is None:
            raise PerpustakaanError("Undo gagal: buku '{}' tidak ada di koleksi.".format(kode))
        status_sebelum = buku["status"]
        status_sesudah = entri["data_pulih"]
        _ubah_status_inti(buku, status_sesudah)
        if aksi == "PINJAM":
            print(
                "Undo berhasil: peminjaman buku '{}' dibatalkan. "
                "Status dikembalikan dari Dipinjam menjadi Tersedia.".format(judul)
            )
        else:
            print(
                "Undo berhasil: pengembalian buku '{}' dibatalkan. "
                "Status dikembalikan dari Tersedia menjadi Dipinjam.".format(judul)
            )
        # nilai_lama = status sebelum Undo, nilai_baru = status sesudah Undo.
        _catat_riwayat_undo(entri, status_sebelum, status_sesudah)

    elif aksi == "HAPUS":
        from services.perpustakaan import sisipkan_buku

        data_pulih = entri["data_pulih"]
        sisipkan_buku(data_pulih, entri.get("posisi", 0))
        print("Undo berhasil: buku '{}' dikembalikan ke koleksi.".format(judul))
        _catat_riwayat_undo(entri, "-", entri.get("ringkasan", "-"))

    else:
        raise PerpustakaanError("Undo gagal: aksi '{}' tidak dikenal.".format(aksi))

    return True


# ---------------------------------------------------------------------------
# U5: Lihat aksi terakhir (peek, tanpa mengubah ukuran stack)
# ---------------------------------------------------------------------------
def _deskripsi_aksi(entri):
    aksi = entri["aksi"]
    kode = entri["kode_buku"]
    judul = entri.get("judul", "-")
    if aksi in ("PINJAM", "KEMBALI"):
        return "{} buku {} (status lama: {})".format(aksi, kode, entri["data_pulih"])
    return "{} buku {} (judul: {})".format(aksi, kode, judul)


def lihat_aksi_terakhir():
    """Menampilkan jumlah aksi yang bisa dibatalkan dan aksi teratas."""
    if stack_undo.is_empty():
        print("Tidak ada aksi yang bisa dibatalkan.")
        return
    print("Aksi yang bisa dibatalkan: {}".format(stack_undo.size()))
    print("Aksi terakhir: {}".format(_deskripsi_aksi(stack_undo.peek())))


# ---------------------------------------------------------------------------
# Wrapper menu CLI (dipanggil dari main.py, menu 20 dan 21)
# ---------------------------------------------------------------------------
def menu_undo():
    """Menu U3: batalkan aksi terakhir."""
    undo_terakhir()


def menu_lihat_aksi_terakhir():
    """Menu U5: lihat aksi yang akan dibatalkan berikutnya."""
    lihat_aksi_terakhir()
