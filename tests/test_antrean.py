"""
test_antrean.py
Uji Tahap 4: class Queue (Q1), Pesan Buku (Q3), Layani Pemesan (Q4),
Lihat Antrean (Q6), dan integrasi dengan undo (Q5 sebagian).
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from models.buku import buat_buku
from services.antrean import (
    Queue,
    antrean_pemesanan,
    bisa_dipinjam_langsung,
    jumlah_pemesan,
    layani_pemesan,
    lihat_antrean_pemesanan,
    pesan_buku,
)
from services.perpustakaan import ambil_buku, koleksi_buku
from services.riwayat import bersihkan_riwayat, daftar_riwayat
from services.status import set_status_buku
from services.storage import sinkronkan_koleksi
from services.undo import bersihkan_undo, rekam_undo, stack_undo


def _input_palsu(jawaban):
    jawaban = iter(jawaban)

    def pengganti(_prompt):
        return next(jawaban, "")

    return pengganti


class TestQueueQ1(unittest.TestCase):
    def test_fifo_enqueue_dequeue_front(self):
        q = Queue()
        self.assertTrue(q.is_empty())
        q.enqueue({"nama": "A"})
        q.enqueue({"nama": "B"})
        q.enqueue({"nama": "C"})
        self.assertEqual(q.size(), 3)
        self.assertEqual(q.front(), {"nama": "A"})  # front tidak mengeluarkan
        self.assertEqual(q.size(), 3)
        self.assertEqual(q.dequeue(), {"nama": "A"})
        self.assertEqual(q.dequeue(), {"nama": "B"})
        self.assertEqual(q.dequeue(), {"nama": "C"})
        self.assertTrue(q.is_empty())

    def test_dequeue_dan_front_kosong_tidak_crash(self):
        q = Queue()
        self.assertIsNone(q.dequeue())
        self.assertIsNone(q.front())
        self.assertTrue(q.is_empty())

    def test_to_list_depan_ke_belakang(self):
        q = Queue()
        q.enqueue(1)
        q.enqueue(2)
        q.enqueue(3)
        self.assertEqual(q.to_list(), [1, 2, 3])


class TestPesanBukuQ3(unittest.TestCase):
    def setUp(self):
        koleksi_buku.append(buat_buku("BKQ1", "Buku Antre", "Pengarang", "Teknologi", "2020"))
        bersihkan_riwayat()
        bersihkan_undo()
        antrean_pemesanan.clear()

    def tearDown(self):
        koleksi_buku[:] = [b for b in koleksi_buku if b["kode_buku"] != "BKQ1"]
        sinkronkan_koleksi(koleksi_buku)
        antrean_pemesanan.clear()
        bersihkan_riwayat()
        bersihkan_undo()

    def _jalankan(self, jawaban, fungsi):
        buf = io.StringIO()
        with patch("builtins.input", side_effect=_input_palsu(jawaban)), redirect_stdout(buf):
            fungsi()
        return buf.getvalue()

    def test_pesan_buku_tercatat_dan_kosongkan_undo(self):
        import services.antrean as mod

        no_awal = mod._nomor_pesan_berikutnya
        rekam_undo("PINJAM", "BKQ1", "Tersedia")  # isi stack supaya ada yang dikosongkan
        ambil_buku("BKQ1")["status"] = "Dipinjam"
        out = self._jalankan(["BKQ1", "Rina"], pesan_buku)
        self.assertIn(
            "Rina masuk antrean buku 'Buku Antre' (no. pesan {}, posisi 1)".format(no_awal), out
        )
        self.assertEqual(jumlah_pemesan("BKQ1"), 1)
        self.assertTrue(stack_undo.is_empty())  # Q3 sukses -> stack kosong

    def test_pesan_buku_tersedia_ditolak(self):
        rekam_undo("PINJAM", "BKQ1", "Tersedia")  # stack berisi entri
        out = self._jalankan(["BKQ1", "Rina"], pesan_buku)
        self.assertIn("tersedia dan tidak ada antrean", out)
        self.assertEqual(jumlah_pemesan("BKQ1"), 0)
        self.assertFalse(stack_undo.is_empty())  # ditolak -> stack tidak dikosongkan

    def test_pesan_buku_nama_kosong_ditolak(self):
        rekam_undo("PINJAM", "BKQ1", "Tersedia")
        ambil_buku("BKQ1")["status"] = "Dipinjam"
        out = self._jalankan(["BKQ1", "  "], pesan_buku)
        self.assertIn("Nama pemesan tidak boleh kosong", out)
        self.assertEqual(jumlah_pemesan("BKQ1"), 0)

    def test_nomor_pesan_global_menaik_hanya_saat_berhasil(self):
        import services.antrean as mod

        no_awal = mod._nomor_pesan_berikutnya
        ambil_buku("BKQ1")["status"] = "Dipinjam"
        self._jalankan(["BKQ1", "Rina"], pesan_buku)  # no. pesan pertama
        self._jalankan(["BKQ1", "  "], pesan_buku)     # gagal: nomor tidak naik
        set_status_buku(ambil_buku("BKQ1"), "Dipinjam")  # buku jadi tidak bisa dipinjam langsung
        self._jalankan(["BKQ1", "Sari"], pesan_buku)   # no. pesan kedua
        q = antrean_pemesanan["BKQ1"]
        self.assertEqual([p["no_pesan"] for p in q.to_list()], [no_awal, no_awal + 1])


class TestLayaniPemesanQ4(unittest.TestCase):
    def setUp(self):
        koleksi_buku.append(buat_buku("BKQ1", "Buku Antre", "Pengarang", "Teknologi", "2020"))
        bersihkan_riwayat()
        bersihkan_undo()
        antrean_pemesanan.clear()
        buku = ambil_buku("BKQ1")
        buku["status"] = "Dipinjam"
        for nama in ("Rina", "Sari"):
            buf = io.StringIO()
            with patch("builtins.input", side_effect=_input_palsu(["BKQ1", nama])), redirect_stdout(buf):
                pesan_buku()
        buku["status"] = "Tersedia"  # buku sudah dikembalikan

    def tearDown(self):
        koleksi_buku[:] = [b for b in koleksi_buku if b["kode_buku"] != "BKQ1"]
        sinkronkan_koleksi(koleksi_buku)
        antrean_pemesanan.clear()
        bersihkan_riwayat()
        bersihkan_undo()

    def _layani(self, jawaban):
        buf = io.StringIO()
        with patch("builtins.input", side_effect=_input_palsu(jawaban)), redirect_stdout(buf):
            layani_pemesan()
        return buf.getvalue()

    def test_layani_y_melayani_pemesan_terdepan(self):
        import services.antrean as mod

        no_awal = mod._nomor_pesan_berikutnya - 2  # dua pemesan dari setUp
        rekam_undo("PINJAM", "BKQ1", "Tersedia")  # isi stack
        out = self._layani(["BKQ1", "y"])
        self.assertIn("dipinjamkan kepada Rina (no. pesan {})".format(no_awal), out)
        self.assertEqual(ambil_buku("BKQ1")["status"], "Dipinjam")
        self.assertEqual(jumlah_pemesan("BKQ1"), 1)  # Sari tersisa
        self.assertTrue(stack_undo.is_empty())  # stack dikosongkan
        # PINJAM_ANTREAN tercatat di riwayat (assert hanya jika aksi dikenal;
        # pada cabang sebelum merge Q5 aksi ini belum terdaftar di AKSI_VALID)
        from services import riwayat as mod_riwayat

        if "PINJAM_ANTREAN" in mod_riwayat.AKSI_VALID:
            self.assertEqual(daftar_riwayat[daftar_riwayat.ukuran - 1]["aksi"], "PINJAM_ANTREAN")

    def test_layani_t_mengeluarkan_satu_pemesan_saja(self):
        n = daftar_riwayat.ukuran
        out = self._layani(["BKQ1", "t"])
        self.assertIn("Rina dikeluarkan dari antrean (tidak jadi)", out)
        self.assertEqual(jumlah_pemesan("BKQ1"), 1)  # Sari tetap
        self.assertEqual(ambil_buku("BKQ1")["status"], "Tersedia")  # status tetap
        self.assertEqual(daftar_riwayat.ukuran, n)  # tidak ada catatan baru
        self.assertEqual(stack_undo.size(), 0)

    def test_layani_n_pemesan_tetap_terdepan(self):
        out = self._layani(["BKQ1", "n"])
        self.assertIn("Rina tetap berada di urutan terdepan", out)
        self.assertEqual(jumlah_pemesan("BKQ1"), 2)
        self.assertEqual(ambil_buku("BKQ1")["status"], "Tersedia")

    def test_layani_buku_masih_dipinjam_ditolak(self):
        set_status_buku(ambil_buku("BKQ1"), "Dipinjam")
        out = self._layani(["BKQ1"])
        self.assertIn("masih berstatus Dipinjam", out)
        self.assertEqual(jumlah_pemesan("BKQ1"), 2)

    def test_layani_tanpa_pemesan(self):
        antrean_pemesanan.clear()
        out = self._layani(["BKQ1"])
        self.assertIn("Tidak ada pemesan untuk buku 'Buku Antre'", out)

    def test_pilihan_invalid_diminta_ulang(self):
        out = self._layani(["BKQ1", "x", "y"])
        self.assertIn("Pilihan tidak dikenal", out)
        self.assertIn("dipinjamkan kepada Rina", out)


class TestLihatAntreanQ6(unittest.TestCase):
    def setUp(self):
        antrean_pemesanan.clear()
        koleksi_buku.append(buat_buku("BKQ1", "Buku Antre", "Pengarang", "Teknologi", "2020"))
        ambil_buku("BKQ1")["status"] = "Dipinjam"
        with patch("builtins.input", side_effect=_input_palsu(["BKQ1", "Rina"])):
            with redirect_stdout(io.StringIO()):
                pesan_buku()

    def tearDown(self):
        koleksi_buku[:] = [b for b in koleksi_buku if b["kode_buku"] != "BKQ1"]
        sinkronkan_koleksi(koleksi_buku)
        antrean_pemesanan.clear()
        bersihkan_riwayat()
        bersihkan_undo()

    def _lihat(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            lihat_antrean_pemesanan()
        return buf.getvalue()

    def test_tampilkan_tabel_dan_berikutnya(self):
        out = self._lihat()
        self.assertIn("Buku: 'Buku Antre' (BKQ1, status Dipinjam, menunggu 1)", out)
        self.assertIn("Berikutnya: Rina.", out)
        self.assertEqual(jumlah_pemesan("BKQ1"), 1)  # ukuran tidak berubah

    def test_kosong(self):
        antrean_pemesanan.clear()
        out = self._lihat()
        self.assertIn("Belum ada antrean pemesanan.", out)


if __name__ == "__main__":
    unittest.main()
