"""
test_status_antrean.py
Uji Q2 Tahap 4: F4 menghormati antrean pemesanan.

Kasus:
    - pinjam buku Tersedia yang punya pemesan -> ditolak sebelum konfirmasi,
      tanpa mengubah status, tanpa entri riwayat, tanpa entri undo
    - kembalikan buku yang punya pemesan -> sukses + pesan tambahan antrean
    - buku tanpa pemesan -> perilaku Tahap 1/3 (tidak berubah)
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from models.buku import buat_buku
from services.perpustakaan import ambil_buku, koleksi_buku
from services.riwayat import bersihkan_riwayat, daftar_riwayat
from services.status import update_status_buku
from services.storage import sinkronkan_koleksi
from services.undo import bersihkan_undo, stack_undo


class TestF4MenghormatiAntrean(unittest.TestCase):
    def setUp(self):
        bersihkan_riwayat()
        bersihkan_undo()
        koleksi_buku.append(buat_buku("BKQ01", "Buku Antrean", "Pengarang X", "Teknologi", "2020"))
        self.buku = ambil_buku("BKQ01")

    def tearDown(self):
        bersihkan_riwayat()
        bersihkan_undo()
        koleksi_buku[:] = [b for b in koleksi_buku if b["kode_buku"] != "BKQ01"]
        sinkronkan_koleksi(koleksi_buku)

    def _jalankan(self, jumlah_pemesan, jawaban=()):
        buf = io.StringIO()
        jawaban = iter(jawaban)

        def input_palsu(_prompt):
            return next(jawaban, "")

        with patch("builtins.input", side_effect=input_palsu), redirect_stdout(buf):
            update_status_buku(jumlah_pemesan=jumlah_pemesan)
        return buf.getvalue()

    def test_pinjam_dengan_pemesan_ditolak_sebelum_konfirmasi(self):
        n_riwayat = daftar_riwayat.ukuran
        out = self._jalankan(2, ["BKQ01"])
        self.assertIn("tidak dapat dipinjam langsung karena memiliki 2 pemesan", out)
        self.assertEqual(self.buku["status"], "Tersedia")  # tidak berubah
        self.assertEqual(daftar_riwayat.ukuran, n_riwayat)  # tanpa riwayat baru
        self.assertTrue(stack_undo.is_empty())  # tanpa entri undo

    def test_kembali_dengan_pemesan_sukses_dan_pesan_tambahan(self):
        self.buku["status"] = "Dipinjam"
        out = self._jalankan(1, ["BKQ01", "y"])
        self.assertIn("berhasil dikembalikan", out)
        self.assertIn("memiliki 1 pemesan di antrean. Gunakan menu Layani pemesan", out)
        self.assertEqual(self.buku["status"], "Tersedia")

    def test_pinjam_tanpa_pemesan_perilaku_tahap1(self):
        out = self._jalankan(0, ["BKQ01", "y", ""])
        self.assertIn("berhasil dipinjam", out)
        self.assertNotIn("pemesan", out)
        self.assertEqual(self.buku["status"], "Dipinjam")


if __name__ == "__main__":
    unittest.main()
