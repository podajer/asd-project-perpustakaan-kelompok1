"""
test_hapus_antrean.py
Uji Q2 Tahap 4: F6 menghormati antrean pemesanan.

Kasus:
    - hapus buku yang punya pemesan -> ditolak sebelum konfirmasi, buku tetap ada
    - hapus buku tanpa pemesan -> perilaku Tahap 1/3 (jalan normal)
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from models.buku import buat_buku
from services.perpustakaan import ambil_buku, koleksi_buku
from services.hapus import hapus_buku
from services.storage import sinkronkan_koleksi


class TestF6MenghormatiAntrean(unittest.TestCase):
    def setUp(self):
        koleksi_buku.append(
            buat_buku("BKH01", "Buku Hapus Antrean", "Pengarang Y", "Fiksi", "2019")
        )

    def tearDown(self):
        koleksi_buku[:] = [b for b in koleksi_buku if b["kode_buku"] != "BKH01"]
        sinkronkan_koleksi(koleksi_buku)

    def _jalankan(self, jumlah_pemesan, jawaban=()):
        buf = io.StringIO()
        jawaban = iter(jawaban)

        def input_palsu(_prompt):
            return next(jawaban, "")

        with patch("builtins.input", side_effect=input_palsu), redirect_stdout(buf):
            hapus_buku(jumlah_pemesan=jumlah_pemesan)
        return buf.getvalue()

    def test_hapus_buku_berpemesan_ditolak_sebelum_konfirmasi(self):
        out = self._jalankan(3, ["BKH01"])
        self.assertIn("tidak dapat dihapus karena masih memiliki 3 pemesan", out)
        # Buku tetap ada di koleksi (tidak terhapus).
        self.assertEqual(ambil_buku("BKH01")["kode_buku"], "BKH01")

    def test_hapus_buku_tanpa_pemesan_perilaku_normal(self):
        out = self._jalankan(0, ["BKH01", "y"])
        self.assertIn("berhasil dihapus", out)
        with self.assertRaises(Exception):
            ambil_buku("BKH01")


if __name__ == "__main__":
    unittest.main()
