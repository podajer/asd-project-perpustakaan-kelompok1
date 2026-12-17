"""
status.py (services)
Fitur 4: Update Status Buku (toggle otomatis Tersedia <-> Dipinjam).
Terintegrasi dengan pencatatan riwayat transaksi dan penyimpanan storage lokal.
"""

from models.buku import STATUS_DIPINJAM, STATUS_TERSEDIA
from services.perpustakaan import ambil_buku, konfirmasi_ya_tidak, koleksi_buku
from services.riwayat import catat_riwayat
from services.storage import sinkronkan_koleksi


def set_status_buku(buku, status_baru):
    """
    Fungsi inti Fitur 4: menulis status buku dan menyimpannya.
    Tidak mencatat riwayat maupun stack undo, sehingga aman dipakai Undo.
    """
    buku["status"] = status_baru
    sinkronkan_koleksi(koleksi_buku)
    return status_baru


def ubah_status(buku, peminjam="Umum"):
    """
    Logika Fitur 4: membalik status buku (Tersedia <-> Dipinjam).
    Mencatat aksi ke riwayat transaksi dan merekamnya ke stack undo.
    Mengembalikan tuple (status_lama, status_baru).
    """
    status_lama = buku["status"]
    status_baru = STATUS_DIPINJAM if status_lama == STATUS_TERSEDIA else STATUS_TERSEDIA
    set_status_buku(buku, status_baru)

    aksi = "PINJAM" if status_baru == STATUS_DIPINJAM else "KEMBALI"
    catat_riwayat(
        aksi,
        buku["kode_buku"],
        buku["judul"],
        status_lama,
        status_baru,
        peminjam=peminjam,
    )
    # Hook F4 (U2): status lama disimpan sebagai teks, bukan dict buku.
    from services.undo import rekam_undo

    rekam_undo(aksi, buku["kode_buku"], status_lama, judul=buku["judul"])

    return status_lama, status_baru


def update_status_buku(jumlah_pemesan=None):
    """
    Tampilan terminal Fitur 4. Arah perubahan ditentukan otomatis dari status saat ini.
    Sebelum diubah, ditampilkan info buku dan diminta konfirmasi (y/n).

    Tahap 4 (Q2): jumlah pemesan diambil dari modul antrean saat parameter
    tidak dikirim (integrasi Tahap 4), sehingga F4 dan F6 memakai fungsi bantu
    Q1 yang sama tanpa import melingkar.
    """
    print("\n=== UPDATE STATUS BUKU ===")
    buku = ambil_buku(input("Masukkan kode buku: "))

    if jumlah_pemesan is None:
        from services.antrean import jumlah_pemesan as hitung_antrean

        jumlah_pemesan = hitung_antrean(buku["kode_buku"])

    status_tujuan = STATUS_DIPINJAM if buku["status"] == STATUS_TERSEDIA else STATUS_TERSEDIA

    # Pemeriksaan antrean (Q2): sebelum konfirmasi y/n ditampilkan.
    if status_tujuan == STATUS_DIPINJAM and jumlah_pemesan > 0:
        print(
            "Buku '{}' tidak dapat dipinjam langsung karena memiliki {} pemesan "
            "di antrean. Gunakan menu Layani pemesan.".format(buku["judul"], jumlah_pemesan)
        )
        return

    print("Judul          : {}".format(buku["judul"]))
    print("Pengarang      : {}".format(buku["pengarang"]))
    print("Status saat ini: {}".format(buku["status"]))

    if not konfirmasi_ya_tidak("Ubah status menjadi {}?".format(status_tujuan)):
        print("Perubahan status dibatalkan.")
        return

    peminjam = "Umum"
    if status_tujuan == STATUS_DIPINJAM:
        input_peminjam = input("Nama Peminjam (kosongkan jika 'Umum'): ").strip()
        if input_peminjam:
            peminjam = input_peminjam

    status_lama, status_baru = ubah_status(buku, peminjam=peminjam)
    kata_kerja = "dipinjam" if status_baru == STATUS_DIPINJAM else "dikembalikan"
    print(
        "Buku '{}' berhasil {}. Status diubah: {} menjadi {}.".format(
            buku["judul"], kata_kerja, status_lama, status_baru
        )
    )
    # Pesan tambahan Q2: pengembalian buku yang punya pemesan.
    if status_baru == STATUS_TERSEDIA and jumlah_pemesan > 0:
        print(
            "Buku '{}' memiliki {} pemesan di antrean. "
            "Gunakan menu Layani pemesan.".format(buku["judul"], jumlah_pemesan)
        )
