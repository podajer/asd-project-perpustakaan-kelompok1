"""
test_undo.py
Unit tests untuk fitur Undo (Tahap 3 / Addendum 3): U1 sampai U5 + lima uji wajib.

Menguji:
    - U1: class Stack (push, pop, peek, is_empty, size) tahan stack kosong
    - U2: F1, F4, F6 merekam otomatis hanya saat aksi berhasil
    - U3: Undo membatalkan aksi teratas, termasuk posisi buku yang dihapus
    - U4: Undo tercatat di riwayat sebagai UNDO dengan aksi_dibatalkan
    - U5: lihat aksi terakhir memakai peek tanpa mengubah ukuran stack
    - Uji wajib (a) sampai (e) sesuai Addendum 3
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from exceptions.custom_exceptions import BukuSedangDipinjamError, KodeDuplikatError
from models.buku import STATUS_DIPINJAM, STATUS_TERSEDIA
from services.hapus import ambil_buku_untuk_dihapus, hapus_dari_koleksi, hapus_buku
from services.perpustakaan import cari_buku_by_kode, koleksi_buku, tambah_buku_baru
from services.riwayat import bersihkan_riwayat, catat_riwayat, daftar_riwayat, tampilkan_riwayat
from services.status import ubah_status, update_status_buku
from services.undo import (
    Stack,
    bersihkan_undo,
    lihat_aksi_terakhir,
    rekam_undo,
    stack_undo,
    undo_terakhir,
)


def tambah(kode, judul="Buku Uji", genre="Teknologi", tahun="2020"):
    return tambah_buku_baru(kode, judul, "Penulis Uji", genre, tahun)


class BasisUndo(unittest.TestCase):
    def setUp(self):
        koleksi_buku.clear()
        bersihkan_riwayat()
        bersihkan_undo()

    def tearDown(self):
        koleksi_buku.clear()
        bersihkan_riwayat()
        bersihkan_undo()

    def tangkap(self, fn):
        buf = io.StringIO()
        with redirect_stdout(buf):
            hasil = fn()
        return hasil, buf.getvalue()


class TestU1Stack(BasisUndo):
    def test_lima_operasi_dasar(self):
        s = Stack()
        self.assertTrue(s.is_empty())
        self.assertEqual(s.size(), 0)
        s.push({"aksi": "TAMBAH"})
        s.push({"aksi": "PINJAM"})
        self.assertEqual(s.size(), 2)
        self.assertEqual(s.peek()["aksi"], "PINJAM")
        self.assertEqual(s.pop()["aksi"], "PINJAM")
        self.assertEqual(s.size(), 1)

    def test_pop_dan_peek_kosong_tidak_crash(self):
        s = Stack()
        self.assertIsNone(s.pop())
        self.assertIsNone(s.peek())


class TestU2RekamOtomatis(BasisUndo):
    def test_f1_merekam_tambah(self):
        tambah("BK001", "Algoritma Dasar", "Teknologi", "2020")
        self.assertEqual(stack_undo.size(), 1)
        entri = stack_undo.peek()
        self.assertEqual(entri["aksi"], "TAMBAH")
        self.assertEqual(entri["kode_buku"], "BK001")
        self.assertEqual(entri["data_pulih"], "-")

    def test_f4_merekam_pinjam_dan_kembali_dengan_status_lama(self):
        tambah("BK001")
        ubah_status(cari_buku_by_kode("BK001"))
        ubah_status(cari_buku_by_kode("BK001"))

        self.assertEqual(stack_undo.size(), 3)
        # Entri teratas = KEMBALI, status lamanya Dipinjam
        self.assertEqual(stack_undo.peek()["aksi"], "KEMBALI")
        self.assertEqual(stack_undo.peek()["data_pulih"], STATUS_DIPINJAM)

        stack_undo.pop()
        self.assertEqual(stack_undo.peek()["aksi"], "PINJAM")
        self.assertEqual(stack_undo.peek()["data_pulih"], STATUS_TERSEDIA)

    def test_f6_merekam_posisi_dan_salinan_buku(self):
        tambah("BK001")
        tambah("BK002")
        buku = cari_buku_by_kode("BK002")
        hapus_dari_koleksi(buku)

        entri = stack_undo.peek()
        self.assertEqual(entri["aksi"], "HAPUS")
        self.assertEqual(entri["posisi"], 1)
        self.assertIsInstance(entri["data_pulih"], dict)
        self.assertEqual(entri["data_pulih"]["judul"], "Buku Uji")

    def test_aksi_gagal_tidak_direkam(self):
        tambah("BK001")
        with self.assertRaises(KodeDuplikatError):
            tambah("BK001")
        self.assertEqual(stack_undo.size(), 1)

    def test_hapus_yang_ditolak_tidak_direkam(self):
        tambah("BK001")
        ubah_status(cari_buku_by_kode("BK001"))
        ukuran = stack_undo.size()
        with self.assertRaises(BukuSedangDipinjamError):
            ambil_buku_untuk_dihapus("BK001")
        self.assertEqual(stack_undo.size(), ukuran)

    def test_jawaban_n_tidak_direkam(self):
        tambah("BK001")
        ukuran = stack_undo.size()
        with patch("builtins.input", side_effect=["BK001", "n"]):
            self.tangkap(update_status_buku)
        self.assertEqual(stack_undo.size(), ukuran)


class TestU3UndoTerakhir(BasisUndo):
    def test_uji_a_lifo_tiga_aksi(self):
        """(a) tambah dua buku, pinjam satu, lalu Undo tiga kali."""
        tambah("BK001", "Buku A", "Fiksi", "2001")
        tambah("BK002", "Buku B", "Fiksi", "2002")
        ubah_status(cari_buku_by_kode("BK002"))

        self.tangkap(undo_terakhir)  # batalkan PINJAM
        self.assertEqual(cari_buku_by_kode("BK002")["status"], STATUS_TERSEDIA)
        self.tangkap(undo_terakhir)  # batalkan TAMBAH BK002
        self.assertIsNone(cari_buku_by_kode("BK002"))
        self.tangkap(undo_terakhir)  # batalkan TAMBAH BK001
        self.assertEqual(koleksi_buku, [])
        self.assertTrue(stack_undo.is_empty())

    def test_uji_b_hapus_kembali_ke_posisi_semula(self):
        """(b) hapus buku Tersedia yang bukan terakhir, lalu Undo."""
        for kode in ("BK001", "BK002", "BK003"):
            tambah(kode, "Judul " + kode)
        hapus_dari_koleksi(cari_buku_by_kode("BK002"))
        self.assertEqual([b["kode_buku"] for b in koleksi_buku], ["BK001", "BK003"])

        self.tangkap(undo_terakhir)
        self.assertEqual([b["kode_buku"] for b in koleksi_buku], ["BK001", "BK002", "BK003"])

    def test_uji_c_kode_tidak_duplikat(self):
        """(c) tambah X, hapus X, tambah X, lalu Undo dua kali."""
        tambah("BKX")
        hapus_dari_koleksi(cari_buku_by_kode("BKX"))
        self.assertIsNone(cari_buku_by_kode("BKX"))
        tambah("BKX")
        self.assertEqual(len([b for b in koleksi_buku if b["kode_buku"] == "BKX"]), 1)

        self.tangkap(undo_terakhir)  # batalkan TAMBAH terakhir
        self.tangkap(undo_terakhir)  # batalkan HAPUS
        kode_x = [b for b in koleksi_buku if b["kode_buku"] == "BKX"]
        self.assertEqual(len(kode_x), 1)

    def test_uji_d_stack_kosong(self):
        """(d) Undo dan lihat aksi saat stack kosong, tidak ada catatan UNDO."""
        _, out1 = self.tangkap(undo_terakhir)
        _, out2 = self.tangkap(lihat_aksi_terakhir)
        self.assertIn("Tidak ada aksi yang bisa dibatalkan.", out1)
        self.assertIn("Tidak ada aksi yang bisa dibatalkan.", out2)
        self.assertEqual(len(daftar_riwayat), 0)

    def test_uji_e_undo_kembali_membuat_buku_dipinjam_lagi(self):
        """(e) pinjam, kembalikan, Undo satu kali, lalu F6 menolak hapus."""
        tambah("BK001")
        ubah_status(cari_buku_by_kode("BK001"))  # PINJAM
        ubah_status(cari_buku_by_kode("BK001"))  # KEMBALI
        self.assertEqual(cari_buku_by_kode("BK001")["status"], STATUS_TERSEDIA)

        self.tangkap(undo_terakhir)
        self.assertEqual(cari_buku_by_kode("BK001")["status"], STATUS_DIPINJAM)
        with self.assertRaises(BukuSedangDipinjamError):
            ambil_buku_untuk_dihapus("BK001")

    def test_undo_hapus_lewat_menu_f6(self):
        """Undo dari alur menu F6 (konfirmasi y) mengembalikan buku ke koleksi."""
        tambah("BK001")
        with patch("builtins.input", side_effect=["BK001", "y"]):
            self.tangkap(hapus_buku)
        self.assertIsNone(cari_buku_by_kode("BK001"))

        _, out = self.tangkap(undo_terakhir)
        self.assertIn("Undo berhasil: buku 'Buku Uji' dikembalikan ke koleksi.", out)
        self.assertIsNotNone(cari_buku_by_kode("BK001"))

    def test_undo_tidak_menambah_stack(self):
        tambah("BK001")
        tambah("BK002")
        sebelum = stack_undo.size()
        self.tangkap(undo_terakhir)
        self.assertEqual(stack_undo.size(), sebelum - 1)
        # Riwayat hanya bertambah satu catatan UNDO.
        self.assertEqual([c["aksi"] for c in daftar_riwayat], ["TAMBAH", "TAMBAH", "UNDO"])


class TestU4UndoDiRiwayat(BasisUndo):
    def test_undo_tambah_mencatat_ringkasan_buku(self):
        tambah("BK001", "Algoritma Dasar", "Teknologi", "2020")
        self.tangkap(undo_terakhir)
        catatan = daftar_riwayat.tail.data
        self.assertEqual(catatan["aksi"], "UNDO")
        self.assertEqual(catatan["aksi_dibatalkan"], "TAMBAH")
        self.assertEqual(catatan["nilai_lama"], "Teknologi; 2020")
        self.assertEqual(catatan["nilai_baru"], "-")

    def test_undo_pinjam_dan_kembali_nilai_status(self):
        tambah("BK001")
        ubah_status(cari_buku_by_kode("BK001"))  # PINJAM
        self.tangkap(undo_terakhir)
        catatan = daftar_riwayat.tail.data
        self.assertEqual(catatan["aksi_dibatalkan"], "PINJAM")
        self.assertEqual(catatan["nilai_lama"], STATUS_DIPINJAM)
        self.assertEqual(catatan["nilai_baru"], STATUS_TERSEDIA)

        ubah_status(cari_buku_by_kode("BK001"))  # PINJAM lagi
        ubah_status(cari_buku_by_kode("BK001"))  # KEMBALI
        self.tangkap(undo_terakhir)
        catatan = daftar_riwayat.tail.data
        self.assertEqual(catatan["aksi_dibatalkan"], "KEMBALI")
        self.assertEqual((catatan["nilai_lama"], catatan["nilai_baru"]), ("Tersedia", "Dipinjam"))

    def test_undo_hapus_nilai_ringkasan(self):
        tambah("BK001", "Algoritma Dasar", "Teknologi", "2020")
        hapus_dari_koleksi(cari_buku_by_kode("BK001"))
        self.tangkap(undo_terakhir)
        catatan = daftar_riwayat.tail.data
        self.assertEqual(catatan["aksi_dibatalkan"], "HAPUS")
        self.assertEqual(catatan["nilai_lama"], "-")
        self.assertEqual(catatan["nilai_baru"], "Teknologi; 2020")

    def test_label_undo_dan_ringkasan_r2(self):
        tambah("BK001")
        hapus_dari_koleksi(cari_buku_by_kode("BK001"))
        self.tangkap(undo_terakhir)
        _, out = self.tangkap(tampilkan_riwayat)
        self.assertIn("UNDO (HAPUS)", out)
        self.assertIn("UNDO 1", out)

    def test_no_urut_tetap_naik_dan_catatan_lama_utuh(self):
        tambah("BK001")
        tambah("BK002")
        self.tangkap(undo_terakhir)
        nomor = [c["no_urut"] for c in daftar_riwayat]
        self.assertEqual(nomor, [1, 2, 3])
        self.assertEqual(daftar_riwayat.head.data["aksi"], "TAMBAH")

    def test_undo_gagal_tidak_dicatat(self):
        self.tangkap(undo_terakhir)
        self.assertEqual(len(daftar_riwayat), 0)


class TestU5LihatAksi(BasisUndo):
    def test_tampil_jumlah_dan_aksi_teratas(self):
        tambah("BK001")
        ubah_status(cari_buku_by_kode("BK001"))
        ukuran = stack_undo.size()
        _, out = self.tangkap(lihat_aksi_terakhir)
        self.assertIn("Aksi yang bisa dibatalkan: 2", out)
        self.assertIn("Aksi terakhir: PINJAM buku BK001 (status lama: Tersedia)", out)
        self.assertEqual(stack_undo.size(), ukuran)

    def test_kosong(self):
        _, out = self.tangkap(lihat_aksi_terakhir)
        self.assertIn("Tidak ada aksi yang bisa dibatalkan.", out)
        self.assertEqual(stack_undo.size(), 0)

    def test_rekam_undo_langsung_terekam(self):
        rekam_undo("HAPUS", "BK009", {"kode_buku": "BK009"}, posisi=0, judul="X")
        entri = stack_undo.peek()
        self.assertEqual(entri["posisi"], 0)
        self.assertEqual(stack_undo.size(), 1)


if __name__ == "__main__":
    unittest.main()
