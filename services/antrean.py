"""
antrean.py (services)
Tahap 4 (Addendum 4): Antrean Pemesanan Buku dengan Queue.

- class Queue buatan sendiri, wadah collections.deque, prinsip FIFO.
- Penampung antrean: dictionary kunci kode_buku -> objek Queue.
- Setiap pemesan = satu dict {"no_pesan": int, "nama_pemesan": str}.
- Fungsi bantu: jumlah_pemesan(kode) dan bisa_dipinjam_langsung(buku)
  dipakai bersama oleh F4, F6, Q3, dan Q4.

Arah import satu arah: modul ini TIDAK di-import oleh services lain;
status.py dan hapus.py menerima jumlah pemesan sebagai parameter,
modul ini menerima data buku sebagai parameter/hasil ambil_buku().
"""

from collections import deque

from models.buku import STATUS_DIPINJAM, STATUS_TERSEDIA
from services.perpustakaan import ambil_buku
from services.status import set_status_buku
from services.undo import bersihkan_undo


# ---------------------------------------------------------------------------
# Q1: class Queue buatan sendiri (FIFO), wadah collections.deque
# ---------------------------------------------------------------------------
class Queue:
    """Antrean FIFO. dequeue/front pada antrean kosong mengembalikan None."""

    def __init__(self):
        self._data = deque()

    def enqueue(self, item):
        """Menambah item di belakang antrean. O(1)."""
        self._data.append(item)

    def dequeue(self):
        """Mengeluarkan item terdepan. Antrean kosong -> None (tidak crash)."""
        if self.is_empty():
            return None
        return self._data.popleft()

    def front(self):
        """Melihat item terdepan tanpa mengeluarkannya. Kosong -> None."""
        if self.is_empty():
            return None
        return self._data[0]

    def is_empty(self):
        return len(self._data) == 0

    def size(self):
        return len(self._data)

    def to_list(self):
        """Salinan isi antrean dari depan ke belakang, hanya untuk tampilan."""
        return list(self._data)


# ---------------------------------------------------------------------------
# Q1: penampung antrean per buku + fungsi bantu bersama
# ---------------------------------------------------------------------------
antrean_pemesanan = {}  # kunci: kode_buku, nilai: objek Queue
_nomor_pesan_berikutnya = 1  # global, tidak dipakai ulang


def jumlah_pemesan(kode_buku):
    """Jumlah pemesan sebuah buku (0 jika belum ada antreiannya)."""
    q = antrean_pemesanan.get(kode_buku)
    return q.size() if q is not None else 0


def bisa_dipinjam_langsung(buku):
    """Buku boleh dipinjam lewat F4 hanya jika Tersedia DAN antreannya kosong."""
    return buku["status"] == STATUS_TERSEDIA and jumlah_pemesan(buku["kode_buku"]) == 0


def _queue_buku(kode_buku):
    """Objek Queue milik satu buku; dibuat saat pemesan pertama masuk."""
    if kode_buku not in antrean_pemesanan:
        antrean_pemesanan[kode_buku] = Queue()
    return antrean_pemesanan[kode_buku]


def _catat_pinjam_antrean(kode_buku, judul, nama_pemesan):
    """Mencatat aksi PINJAM_ANTREAN (Q5). Memakai fungsi riwayat yang sama."""
    try:
        from services.riwayat import catat_pinjam_antrean

        catat_pinjam_antrean(kode_buku, judul, nama_pemesan)
        return
    except ImportError:
        pass  # cabang tanpa Q5: lanjut ke fallback di bawah
    from services.riwayat import catat_riwayat
    from exceptions.custom_exceptions import InputTidakValidError

    try:
        catat_riwayat("PINJAM_ANTREAN", kode_buku, judul, "Tersedia", "Dipinjam")
    except InputTidakValidError:
        # Cabang riwayan Q5 belum tergabung: aksi belum dikenal di sini.
        # Rekaman penuh aktif otomatis setelah semua branch Tahap 4 di-merge.
        pass


# ---------------------------------------------------------------------------
# Q3: Pesan Buku (masuk antrean)
# ---------------------------------------------------------------------------
def pesan_buku():
    """Mendaftarkan anggota ke antrean buku yang tidak bisa dipinjam langsung."""
    global _nomor_pesan_berikutnya

    print("\n=== PESAN BUKU (MASUK ANTREAN) ===")
    kode = input("Masukkan kode buku: ").strip()
    if not kode:
        print("Kode buku tidak boleh kosong.")
        return

    try:
        buku = ambil_buku(kode)
    except Exception as salah:  # BukuTidakDitemukanError / DataKosongError
        print(salah)
        return

    nama = input("Nama pemesan: ").strip()
    if not nama:
        print("Nama pemesan tidak boleh kosong.")
        return

    if bisa_dipinjam_langsung(buku):
        print(
            "Buku '{}' tersedia dan tidak ada antrean. "
            "Gunakan menu Update status untuk meminjam.".format(buku["judul"])
        )
        return

    pemesan = {"no_pesan": _nomor_pesan_berikutnya, "nama_pemesan": nama}
    q = _queue_buku(kode)
    q.enqueue(pemesan)
    _nomor_pesan_berikutnya += 1

    # Antrean berubah: stack undo dikosongkan (aturan Tahap 4).
    bersihkan_undo()

    print(
        "Pemesan {} masuk antrean buku '{}' (no. pesan {}, posisi {}).".format(
            nama, buku["judul"], pemesan["no_pesan"], q.size()
        )
    )


# ---------------------------------------------------------------------------
# Q4: Layani Pemesan (pinjamkan dari antrean)
# ---------------------------------------------------------------------------
def layani_pemesan():
    """Meminjamkan buku kepada pemesan terdepan setelah buku dikembalikan."""
    print("\n=== LAYANI PEMESAN ===")
    kode = input("Masukkan kode buku: ").strip()
    try:
        buku = ambil_buku(kode)
    except Exception as salah:
        print(salah)
        return

    if jumlah_pemesan(kode) == 0:
        print("Tidak ada pemesan untuk buku '{}'.".format(buku["judul"]))
        return
    if buku["status"] != STATUS_TERSEDIA:
        print(
            "Buku '{}' masih berstatus Dipinjam. "
            "Pemesan baru bisa dilayani setelah buku dikembalikan.".format(buku["judul"])
        )
        return

    q = antrean_pemesanan[kode]
    pemesan = q.front()  # lihat dulu; dequeue hanya setelah pilihan y/t
    print(
        "Pemesan terdepan: {} (no. pesan {}).".format(
            pemesan["nama_pemesan"], pemesan["no_pesan"]
        )
    )

    while True:
        pilihan = input("Pinjamkan kepadanya? (y: pinjamkan, t: tidak jadi, n: kembali): ")
        pilihan = pilihan.strip().lower()
        if pilihan == "y":
            q.dequeue()
            set_status_buku(buku, STATUS_DIPINJAM)  # fungsi inti, bukan F4
            _catat_pinjam_antrean(kode, buku["judul"], pemesan["nama_pemesan"])
            bersihkan_undo()  # antrean berubah: stack undo dikosongkan
            print(
                "Buku '{}' dipinjamkan kepada {} (no. pesan {}). "
                "Status diubah: Tersedia menjadi Dipinjam.".format(
                    buku["judul"], pemesan["nama_pemesan"], pemesan["no_pesan"]
                )
            )
            return
        if pilihan == "t":
            q.dequeue()
            print(
                "Pemesan {} dikeluarkan dari antrean (tidak jadi).".format(
                    pemesan["nama_pemesan"]
                )
            )
            return
        if pilihan == "n":
            print(
                "Proses dibatalkan. Pemesan {} tetap berada di urutan terdepan.".format(
                    pemesan["nama_pemesan"]
                )
            )
            return
        print("Pilihan tidak dikenal. Masukkan y, t, atau n.")


# ---------------------------------------------------------------------------
# Q6: Lihat Antrean Pemesanan
# ---------------------------------------------------------------------------
def lihat_antrean_pemesanan():
    """Menampilkan seluruh antrean dikelompokkan per buku (paling lama dulu)."""
    print("\n=== ANTREAN PEMESANAN ===")
    kode_ada = [k for k in antrean_pemesanan if jumlah_pemesan(k) > 0]
    if not kode_ada:
        print("Belum ada antrean pemesanan.")
        return

    for kode in kode_ada:
        q = antrean_pemesanan[kode]
        try:
            buku = ambil_buku(kode)
            judul = buku["judul"]
            status = buku["status"]
        except Exception:
            judul, status = "(buku sudah tidak ada di koleksi)", "-"
        print("Buku: '{}' ({}, status {}, menunggu {})".format(judul, kode, status, q.size()))
        print("Posisi | No. Pesan | Nama Pemesan")
        for posisi, pemesan in enumerate(q.to_list(), start=1):
            print("{:>6} | {:>9} | {}".format(posisi, pemesan["no_pesan"], pemesan["nama_pemesan"]))
        pemesan_terdepan = q.front()
        if pemesan_terdepan is not None:
            print("Berikutnya: {}.".format(pemesan_terdepan["nama_pemesan"]))
