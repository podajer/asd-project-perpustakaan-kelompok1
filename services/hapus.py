"""
hapus.py (services)
Fitur 6: Hapus Buku (tidak boleh jika berstatus Dipinjam, wajib konfirmasi).
"""

from exceptions.custom_exceptions import BukuSedangDipinjamError
from models.buku import STATUS_DIPINJAM
from services.perpustakaan import ambil_buku, konfirmasi_ya_tidak, koleksi_buku
from services.riwayat import catat_riwayat
from services.storage import sinkronkan_koleksi


def ambil_buku_untuk_dihapus(kode):
    """
    Logika Fitur 6 (tahap pengecekan): memastikan buku boleh dihapus.
    Melempar DataKosongError, BukuTidakDitemukanError, atau BukuSedangDipinjamError.
    Pengecekan status dilakukan sebelum konfirmasi ditampilkan.
    """
    buku = ambil_buku(kode)
    if buku["status"] == STATUS_DIPINJAM:
        raise BukuSedangDipinjamError(buku["judul"])
    return buku


def hapus_buku_inti(buku):
    """
    Fungsi inti Fitur 6: membuang buku dari koleksi.
    Tidak mencatat riwayat maupun stack undo, sehingga aman dipakai Undo TAMBAH.
    """
    koleksi_buku.remove(buku)
    sinkronkan_koleksi(koleksi_buku)


def hapus_dari_koleksi(buku):
    """Logika Fitur 6 (tahap penghapusan): catat posisi, hapus, lalu rekam."""
    posisi = koleksi_buku.index(buku)
    ringkasan = "{}; {}".format(buku.get("genre", "-"), buku.get("tahun_terbit", "-"))
    data_pulih = buku.copy()

    hapus_buku_inti(buku)
    # Hook F6 (R1): catat aksi HAPUS setelah buku benar-benar dihapus.
    catat_riwayat(
        "HAPUS",
        buku["kode_buku"],
        buku["judul"],
        ringkasan,
        "-",
    )
    # Hook F6 (U2): posisi dan salinan dict buku dicatat SEBELUM dihapus.
    from services.undo import rekam_undo

    rekam_undo(
        "HAPUS",
        buku["kode_buku"],
        data_pulih,
        posisi=posisi,
        judul=buku["judul"],
        ringkasan=ringkasan,
    )


def hapus_buku(jumlah_pemesan=None):
    """
    Tampilan terminal Fitur 6: cek -> tampilkan detail -> konfirmasi (y/n) -> hapus.

    Tahap 4 (Q2): jumlah pemesan diambil dari modul antrean saat parameter
    tidak dikirim (integrasi Tahap 4). Buku yang masih punya pemesan tidak
    boleh dihapus; pemeriksaan sebelum konfirmasi y/n.
    """
    print("\n=== HAPUS BUKU ===")
    buku = ambil_buku_untuk_dihapus(input("Masukkan kode buku yang akan dihapus: "))

    if jumlah_pemesan is None:
        from services.antrean import jumlah_pemesan as hitung_antrean

        jumlah_pemesan = hitung_antrean(buku["kode_buku"])

    # Pemeriksaan antrean (Q2): sebelum detail dan konfirmasi ditampilkan.
    if jumlah_pemesan > 0:
        print(
            "Buku '{}' tidak dapat dihapus karena masih memiliki {} pemesan "
            "di antrean. Layani atau keluarkan pemesan terlebih dahulu.".format(
                buku["judul"], jumlah_pemesan
            )
        )
        return

    print("Judul     : {}".format(buku["judul"]))
    print("Pengarang : {}".format(buku["pengarang"]))
    print("Genre     : {}".format(buku["genre"]))
    print("Status    : {}".format(buku["status"]))

    if not konfirmasi_ya_tidak("Yakin ingin menghapus buku ini?"):
        print("Penghapusan dibatalkan.")
        return

    hapus_dari_koleksi(buku)
    print(
        "Buku '{}' dengan kode {} berhasil dihapus dari koleksi.".format(
            buku["judul"], buku["kode_buku"]
        )
    )
