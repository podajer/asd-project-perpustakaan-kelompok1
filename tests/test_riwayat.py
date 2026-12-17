"""
test_riwayat.py
Unit tests untuk fitur riwayat (Tahap 2 / Addendum 2): R1 sampai R4.

Menguji:
    - struktur Doubly Linked List buatan sendiri (Node, head, tail, prev/next)
    - R1: pencatatan otomatis + 7 atribut wajib + no_urut unik & naik
    - R2: tampilkan seluruh riwayat + ringkasan per aksi
    - R3: tampilkan riwayat per buku (exact match, kode tak ditemukan)
    - R4: N riwayat terbaru (urutan terbalik, N > jumlah), validasi N
"""

import io
import unittest
from contextlib import redirect_stdout

from exceptions.custom_exceptions import (
    DataKosongError,
    InputTidakValidError,
    PerpustakaanError,
)
from models.buku import STATUS_DIPINJAM, STATUS_TERSEDIA
from services.riwayat import (
    Node,
    bersihkan_riwayat,
    catat_pinjam_antrean,
    catat_riwayat,
    catat_transaksi,
    daftar_riwayat,
    tampilkan_riwayat,
    tampilkan_riwayat_buku,
    tampilkan_riwayat_terbaru,
)
from services.status import ubah_status


class TestStrukturLinkedList(unittest.TestCase):
    def setUp(self):
        bersihkan_riwayat()

    def tearDown(self):
        bersihkan_riwayat()

    def test_node_punya_prev_dan_next(self):
        node = Node({"aksi": "TAMBAH"})
        self.assertIsNone(node.prev)
        self.assertIsNone(node.next)

    def test_insert_akhir_menyambung_prev_next(self):
        catat_riwayat("TAMBAH", "BK001", "Buku A", "-", "Fiksi; 2020")
        catat_riwayat("PINJAM", "BK001", "Buku A", "Tersedia", "Dipinjam")

        self.assertEqual(len(daftar_riwayat), 2)
        # head dan tail menunjuk node yang benar
        self.assertEqual(daftar_riwayat.head.data["no_urut"], 1)
        self.assertEqual(daftar_riwayat.tail.data["no_urut"], 2)
        # pointer dirangkai dua arah
        self.assertIs(daftar_riwayat.tail.prev, daftar_riwayat.head)
        self.assertIs(daftar_riwayat.head.next, daftar_riwayat.tail)


class TestCatatRiwayatR1(unittest.TestCase):
    def setUp(self):
        bersihkan_riwayat()

    def tearDown(self):
        bersihkan_riwayat()

    def test_atribut_wajib_lengkap(self):
        rec = catat_riwayat("PINJAM", "BK001", "Algoritma", "Tersedia", "Dipinjam")
        for kunci in (
            "no_urut",
            "aksi",
            "kode_buku",
            "judul",
            "nilai_lama",
            "nilai_baru",
            "waktu",
        ):
            self.assertIn(kunci, rec)
        self.assertEqual(rec["aksi"], "PINJAM")
        self.assertEqual(rec["nilai_lama"], "Tersedia")
        self.assertEqual(rec["nilai_baru"], "Dipinjam")

    def test_no_urut_naik_dan_unik(self):
        catat_riwayat("TAMBAH", "BK001", "A", "-", "Fiksi; 2020")
        catat_riwayat("TAMBAH", "BK002", "B", "-", "Sains; 2021")
        catat_riwayat("HAPUS", "BK002", "B", "Sains; 2021", "-")
        nomor = [c["no_urut"] for c in daftar_riwayat]
        self.assertEqual(nomor, [1, 2, 3])

    def test_aksi_tidak_dikenal_ditolak(self):
        # UNDO kini sah (Tahap 3), jadi aksi yang benar-benar asing yang diuji.
        with self.assertRaises(InputTidakValidError):
            catat_riwayat("HAPUS_SEMUA", "BK001", "A", "-", "-")

    def test_kompatibilitas_catat_transaksi(self):
        log = catat_transaksi("BK001", "Struktur Data", "PINJAM", "Budi")
        self.assertEqual(log["aksi"], "PINJAM")
        self.assertEqual(log["nilai_lama"], "Tersedia")
        self.assertEqual(log["nilai_baru"], "Dipinjam")
        self.assertEqual(log["peminjam"], "Budi")


class TestUbahStatusHookF4(unittest.TestCase):
    def setUp(self):
        bersihkan_riwayat()
        self.buku = {
            "kode_buku": "BK001",
            "judul": "Struktur Data",
            "pengarang": "Budi",
            "genre": "Komputer",
            "tahun_terbit": 2021,
            "status": STATUS_TERSEDIA,
        }

    def tearDown(self):
        bersihkan_riwayat()

    def test_pinjam_dan_kembali_tercatat(self):
        ubah_status(self.buku, peminjam="Ahmad")
        self.assertEqual(len(daftar_riwayat), 1)
        self.assertEqual(daftar_riwayat[0]["aksi"], "PINJAM")

        ubah_status(self.buku)
        self.assertEqual(len(daftar_riwayat), 2)
        self.assertEqual(daftar_riwayat[1]["aksi"], "KEMBALI")


class TestTampilkanR2R3R4(unittest.TestCase):
    def setUp(self):
        bersihkan_riwayat()
        catat_riwayat("TAMBAH", "BK001", "Algoritma Dasar", "-", "Teknologi; 2020")
        catat_riwayat("PINJAM", "BK001", "Algoritma Dasar", "Tersedia", "Dipinjam")
        catat_riwayat("KEMBALI", "BK001", "Algoritma Dasar", "Dipinjam", "Tersedia")
        catat_riwayat("PINJAM", "BK002", "Sapiens", "Tersedia", "Dipinjam")

    def tearDown(self):
        bersihkan_riwayat()

    def _tangkap(self, fn, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            fn(*args)
        return buf.getvalue()

    def test_r2_tampil_semua_dan_ringkasan(self):
        out = self._tangkap(tampilkan_riwayat)
        self.assertIn("RIWAYAT PERPUSTAKAAN", out)
        self.assertIn(
            "Ringkasan: TAMBAH 1 | PINJAM 2 | KEMBALI 1 | HAPUS 0 | UNDO 0 | "
            "PINJAM_ANTREAN 0 | Total 4",
            out,
        )

    def test_pinjam_antrean_tercatat_dan_tampil_di_r2_r3_r4(self):
        catat_pinjam_antrean("BK001", "Algoritma Dasar", "Rina")
        catatan = daftar_riwayat[daftar_riwayat.ukuran - 1]
        self.assertEqual(catatan["aksi"], "PINJAM_ANTREAN")
        self.assertEqual(catatan["nilai_lama"], "Tersedia")
        self.assertEqual(catatan["nilai_baru"], "Dipinjam")
        self.assertEqual(catatan["keterangan"], "Rina")

        # R2: ringkasan ikut menghitung PINJAM_ANTREAN
        out = self._tangkap(tampilkan_riwayat)
        self.assertIn("PINJAM_ANTREAN 1 | Total 5", out)

        # R3: catatan PINJAM_ANTREAN muncul pada riwayat buku yang sama
        out = self._tangkap(tampilkan_riwayat_buku, "BK001")
        self.assertIn("PINJAM_ANTREAN", out)

        # R4: catatan PINJAM_ANTREAN muncul pada N terbaru
        out = self._tangkap(tampilkan_riwayat_terbaru, 2)
        self.assertIn("PINJAM_ANTREAN", out)

    def test_r2_kosong(self):
        bersihkan_riwayat()
        with self.assertRaises(PerpustakaanError):
            tampilkan_riwayat()

    def test_r3_filter_per_buku(self):
        out = self._tangkap(tampilkan_riwayat_buku, "BK001")
        self.assertIn("Menampilkan 3 riwayat untuk buku BK001", out)
        # BK002 tidak ikut tampil
        self.assertNotIn("Sapiens", out)

    def test_r3_buku_terhapus_tetap_bisa_dicari(self):
        # BK009 tidak ada di koleksi, tapi punya riwayat
        catat_riwayat("TAMBAH", "BK009", "Buku Lama", "-", "Fiksi; 2001")
        out = self._tangkap(tampilkan_riwayat_buku, "BK009")
        self.assertIn("Buku Lama", out)

    def test_r3_kode_kosong(self):
        with self.assertRaises(DataKosongError):
            tampilkan_riwayat_buku("   ")

    def test_r3_tidak_ditemukan(self):
        with self.assertRaises(PerpustakaanError):
            tampilkan_riwayat_buku("XXX")

    def test_r4_urutan_terbaru(self):
        out = self._tangkap(tampilkan_riwayat_terbaru, 2)
        self.assertIn("Menampilkan 2 riwayat terbaru", out)
        idx_pinjam_bk002 = out.index("BK002")
        idx_kembali_bk001 = out.index("KEMBALI")
        self.assertLess(idx_pinjam_bk002, idx_kembali_bk001)

    def test_r4_n_lebih_besar_dari_jumlah(self):
        out = self._tangkap(tampilkan_riwayat_terbaru, 99)
        self.assertIn("Menampilkan 4 riwayat terbaru", out)

    def test_r4_n_tidak_valid(self):
        for nilai in ("abc", "0", "-1"):
            with self.assertRaises(InputTidakValidError):
                tampilkan_riwayat_terbaru(nilai)


if __name__ == "__main__":
    unittest.main()
