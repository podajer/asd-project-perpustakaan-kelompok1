# Sistem Perpustakaan Mini - Kelompok 1

Project semester Algoritma dan Struktur Data, Program Studi Sistem Informasi FTI Universitas Merdeka Malang, 2026/2027.

**Dosen Pengampu:** Amadea Permana Sanusi, S.Tr.T., M.Tr.Kom

---

## 1. Anggota Kelompok
| No | Nama Lengkap | NIM | GitHub Username | Email |
|:--:|:-----------------------------|:-----------:|:-------------------:|:-------------------------------------:|
| 1  | M Affan Arriza Zamzami       | 25083000078 | `podajer`           | `octaarriza@gmail.com`                |
| 2  | Kinantara Ridho A.           | 25083000035 | `arsyllxd`          | `kinantara2005@gmail.com`             |
| 3  | Yehudha Muman                | 25083000058 | `yehudhamuman-hub`  | `shinryujin4646@gmail.com`            |
| 4  | Figo Alvaro                  | 25083000069 | `fgal-max`          | `25083000069@student.unmer.ac.id`     |
| 5  | Apriliano Steniluciano Nabat | 25083000067 | `aprilianonabat-bit`| `aprilianonabat@gmail.com`            |

---

## 2. Deskripsi Sistem
**Sistem Perpustakaan Mini** adalah aplikasi berbasis antarmuka baris perintah (CLI) yang dibangun dengan bahasa Python untuk mengelola koleksi buku perpustakaan secara interaktif. Sistem ini mengimplementasikan konsep struktur data **Array of Struct (list of dictionary)** dalam memori, database persistensi file lokal (JSON), serta berbagai algoritma dasar seperti pencarian (linear search & filtering), pengurutan (*sorting*), log riwayat transaksi, dan ekspor data.

---

## 3. Fitur Utama
1. **Tambah Buku Baru**: Menambahkan buku baru ke koleksi dengan validasi data input.
2. **Tampilkan Semua Buku**: Menampilkan seluruh data dalam format tabel rapi.
3. **Cari Buku**: Mencari buku berdasarkan kode atau kata kunci pada judul.
4. **Update Status Buku**: Mengubah status ketersediaan buku (`Tersedia` / `Dipinjam`) dan otomatis mencatat ke log riwayat transaksi.
5. **Filter Buku Berdasarkan Genre**: Menyaring daftar buku sesuai genre tertentu.
6. **Hapus Buku**: Menghapus data buku tertentu berdasarkan kode.
7. **Edit Data Buku**: Mengubah informasi buku yang sudah ada.
8. **Daftar Buku Dipinjam**: Menampilkan buku-buku yang sedang berstatus dipinjam.
9. **Statistik Koleksi per Genre**: Ringkasan jumlah dan statistik buku per genre.
10. **Cari Berdasarkan Pengarang**: Menemukan buku karya penulis tertentu.
11. **Filter Rentang Tahun**: Menyaring buku berdasarkan rentang tahun publikasi.
12. **Hapus Semua Buku per Genre**: Menghapus seluruh buku dengan genre terpilih sekaligus.
13. **Urutkan Koleksi (Sorting)**: Mengurutkan buku berdasarkan judul, tahun terbit, atau pengarang secara menaik (*ascending*) atau menurun (*descending*).
14. **Ekspor Data (CSV / JSON)**: Mengekspor koleksi buku ke file `.csv` atau `.json` untuk kebutuhan backup dan integrasi.
15. **Riwayat Peminjaman & Pengembalian**: Menelusuri seluruh riwayat aktivitas transaksi buku yang disimpan dalam **Doubly Linked List** (fitur R1–R4 Addendum 2).
16. **Database Persistensi Lokal**: Otomatis menyimpan dan memuat data buku & riwayat dari folder `data/` sehingga data tidak hilang saat program ditutup.
17. **Muat Data Contoh**: Menyediakan sample data dummy untuk demonstrasi aplikasi.
18. **Undo Aksi Terakhir** (menu 20): Membatalkan aksi terakhir yang mengubah data (tambah, pinjam, kembali, hapus) memakai **Stack** LIFO (fitur U3 Addendum 3).
19. **Lihat Aksi Terakhir** (menu 21): Menampilkan jumlah aksi yang bisa dibatalkan dan aksi teratas tanpa membatalkannya (fitur U5 Addendum 3).

---

## 4. Struktur Direktori Proyek
```text
asd-project-perpustakaan-kelompok1/
├── data/
│   ├── koleksi_buku.json          # Database lokal JSON koleksi buku
│   └── riwayat_transaksi.json     # Log riwayat peminjaman & pengembalian
├── exceptions/
│   ├── __init__.py
│   └── custom_exceptions.py       # Custom exception handling
├── models/
│   ├── __init__.py
│   └── buku.py                    # Representasi struct data buku
├── services/
│   ├── __init__.py
│   ├── perpustakaan.py            # State koleksi buku & data contoh
│   ├── cari.py                    # Pencarian buku
│   ├── cari_pengarang.py          # Pencarian buku berdasar pengarang
│   ├── dipinjam.py                # Filter buku dipinjam
│   ├── edit.py                    # Edit data buku
│   ├── ekspor.py                  # Ekspor data CSV & JSON
│   ├── hapus.py                   # Hapus buku spesifik
│   ├── hapus_genre.py             # Hapus buku massal per genre
│   ├── rentang_tahun.py           # Filter buku rentang tahun
│   ├── riwayat.py                 # Log riwayat peminjaman/pengembalian
│   ├── statistik.py               # Statistik koleksi
│   ├── status.py                  # Update status pinjam/kembali
│   ├── storage.py                 # Persistensi data lokal JSON
│   ├── tampil.py                  # Tampil tabel & filter genre
│   └── urutkan.py                 # Algoritma pengurutan (Sorting)
├── tests/
│   ├── __init__.py
│   ├── test_perpustakaan.py       # Unit tests fitur utama
│   ├── test_riwayat.py            # Unit tests riwayat transaksi
│   ├── test_storage.py            # Unit tests modul storage persistensi
│   └── test_urutkan_dan_ekspor.py # Unit tests fitur sort & ekspor
├── main.py                        # File entry point program
├── README.md                      # Dokumentasi proyek
└── .gitignore                     # Konfigurasi pengabaian file Git
```

---

## 5. Cara Menjalankan Program
Pastikan Python 3.x telah terinstal di komputer Anda.

1. **Jalankan aplikasi utama:**
   ```bash
   python main.py
   ```
2. **Jalankan seluruh Unit Tests (71 tests):**
   ```bash
   python -m unittest discover tests
   ```

---

## 6. Standar Branching Git (Git Flow)
Proyek ini mengadopsi standar **Git Flow** kolaboratif:
- **`main`**: Branch rilis produksi yang stabil, bersih, dan memuat seluruh fitur final.
- **`develop`**: Branch integrasi utama tempat penggabungan fitur sebelum dirilis ke `main`.
- **`feat/<nama-fitur>`**: Branch pengembangan fitur baru per anggota tim:
  - `feat/cari` : Pencarian buku dan pengarang
  - `feat/edit-dan-pinjam` : Fitur edit buku dan daftar buku dipinjam
  - `feat/hapus` : Fitur hapus buku dan hapus per genre
  - `feat/tampil-filter` : Tampil tabel buku dan filter genre
  - `feat/update-status` : Toggle status ketersediaan buku
  - `feat/urut-dan-ekspor` : Algoritma sorting dan ekspor data CSV/JSON
  - `feat/riwayat-dan-ringkasan` : Log riwayat transaksi buku
  - `feat/database-persistensi-lokal` : Penyimpanan otomatis file database lokal
  - `feat/dokumentasi-dan-perapihan` : Perapihan dokumentasi dan struktur repo
  - `feat/undo` : Fitur Undo (Stack) — Addendum 3

---

## 7. Addendum 2 — Riwayat Peminjaman dengan Linked List (Tahap 2)

Riwayat transaksi disimpan dalam **Doubly Linked List** buatan sendiri (`services/riwayat.py`): class `Node` (punya `prev` dan `next`) dan class `LinkedListRiwayat` (punya `head` dan `tail`). Setiap node menyimpan satu `dict` riwayat dengan 7 atribut wajib: `no_urut`, `aksi`, `kode_buku`, `judul`, `nilai_lama`, `nilai_baru`, `waktu`. Data riwayat tidak disimpan di `list`/`deque`/`dict` bawaan Python; hanya rantai linked list milik sendiri.

### Fitur yang Sudah Ada (R1–R4)
- **R1 · Catat Riwayat Otomatis**: F1 (Tambah), F4 (Pinjam/Kembali), dan F6 (Hapus) otomatis mencatat satu node baru lewat satu fungsi `catat_riwayat()`. Pencatatan hanya terjadi bila aksi berhasil dan (untuk Hapus) setelah konfirmasi `y`.
- **R2 · Tampilkan Seluruh Riwayat** (menu 17): tabel riwayat dari terlama ke terbaru hasil traversal `head → tail`, plus ringkasan jumlah catatan per aksi.
- **R3 · Tampilkan Riwayat per Buku** (menu 18): menampilkan jejak satu buku berdasarkan `kode_buku` (exact match). Buku yang sudah dihapus dari koleksi tetap bisa dicari riwayatnya.
- **R4 · Riwayat N Terbaru** (menu 19): menampilkan N catatan terbaru (baru → lama) dengan menelusuri dari `tail` lewat `prev`. N divalidasi harus bilangan bulat > 0; jika N > jumlah catatan, semua catatan ditampilkan.

### Kompleksitas Operasi
| Operasi | Struktur | Big-O |
|---|---|---|
| Catat riwayat (R1) | Doubly + `tail` | O(1) |
| Tampilkan semua (R2) | traversal `head → tail` | O(n) |
| Filter per buku (R3) | traversal penuh | O(n) |
| N terbaru (R4) | traversal `tail → prev` | O(N) |

### Pembagian Tugas Tahap 2
| Anggota | GitHub | Tugas |
|---|---|---|
| M Affan Arriza Zamzami | `podajer` | Hook F1 (`tambah_buku` → `catat_riwayat`), integrasi & merge ke develop/main |
| Kinantara Ridho A. | `arsyllxd` | Dokumentasi: fitur R1–R4 dan pembagian tugas di README |
| Yehudha Muman | `yehudhamuman-hub` | `services/riwayat.py`: Node + Doubly Linked List, R2/R3/R4, unit test |
| Figo Alvaro | `fgal-max` | Hook F4 (`status.py` → `catat_riwayat` untuk PINJAM/KEMBALI) |
| Apriliano Steniluciano Nabat | `aprilianonabat-bit` | Hook F6 (`hapus.py` → `catat_riwayat` untuk HAPUS) |

---

## 8. Addendum 3 — Undo dengan Stack (Tahap 3)

Setiap aksi yang berhasil mengubah data direkam sebagai satu `dict` di dalam **Stack** buatan sendiri (`services/undo.py`), sehingga aksi paling baru bisa dibatalkan lebih dulu (LIFO). Stack undo terpisah dari riwayat: riwayat adalah catatan permanen berbentuk Doubly Linked List, sedangkan stack undo menyusut setiap kali dipakai.

### Fitur yang Sudah Ada (U1–U5)
- **U1 · Modul Stack Undo**: class `Stack` di `services/undo.py` dengan lima operasi `push`, `pop`, `peek`, `is_empty`, `size`. `pop()` dan `peek()` pada stack kosong mengembalikan `None`, tidak crash.
- **U2 · Rekam Aksi Otomatis**: F1 (Tambah), F4 (Pinjam/Kembali), dan F6 (Hapus) otomatis memanggil satu fungsi `rekam_undo()` tepat di samping `catat_riwayat()`. Hanya aksi berhasil yang direkam; hapus direkam setelah konfirmasi `y`. `data_pulih` berisi `"-"` (TAMBAH), status lama (PINJAM/KEMBALI), atau salinan `dict` buku beserta `posisi` (HAPUS).
- **U3 · Undo Aksi Terakhir** (menu 20): membatalkan satu aksi teratas. TAMBAH menghapus buku, PINJAM/KEMBALI mengembalikan status lama, HAPUS menyisipkan kembali buku pada posisi semula. Undo memakai fungsi inti (`tambah_buku_inti`, `set_status_buku`, `hapus_buku_inti`) sehingga tidak memanggil F1/F4/F6 dan tidak menambah entri baru ke stack.
- **U4 · Catat Undo ke Riwayat**: setiap Undo berhasil menambah catatan `UNDO` dengan atribut `aksi_dibatalkan`. Riwayat menampilkan `UNDO (PINJAM)` dan ringkasan R2 ikut menghitung UNDO; R3 dan R4 tetap berjalan.
- **U5 · Lihat Aksi Terakhir** (menu 21): menampilkan jumlah aksi yang bisa dibatalkan dan aksi teratas memakai `peek()`; ukuran stack tidak berubah.

### Kompleksitas Operasi
| Operasi | Struktur | Big-O |
|---|---|---|
| `push` | list di ujung atas | O(1) |
| `pop` | list di ujung atas | O(1) |
| `peek` | list di ujung atas | O(1) |
| Undo | ambil satu entri + ubah data | O(1) |

### Pembagian Tugas Tahap 3
| Anggota | GitHub | Tugas |
|---|---|---|
| M Affan Arriza Zamzami | `podajer` | Hook F1: `tambah_buku_inti` + `rekam_undo` TAMBAH, integrasi & merge ke develop/main |
| Kinantara Ridho A. | `arsyllxd` | Dokumentasi: fitur U1–U5, kompleksitas, dan pembagian tugas Tahap 3 |
| Yehudha Muman | `yehudhamuman-hub` | `services/undo.py` (class Stack, `rekam_undo`, `undo_terakhir`), aksi UNDO di `riwayat.py`, menu 20/21, unit test |
| Figo Alvaro | `fgal-max` | Hook F4: `set_status_buku` + `rekam_undo` PINJAM/KEMBALI |
| Apriliano Steniluciano Nabat | `aprilianonabat-bit` | Hook F6: `hapus_buku_inti` + `rekam_undo` HAPUS beserta `posisi` |

### Catatan untuk Laporan Akhir
1. **Struktur dan alasan**: Undo memakai Stack karena pembatalan selalu mengambil aksi paling baru (LIFO). Tiap entri menyimpan `aksi`, `kode_buku`, `data_pulih` (status lama untuk PINJAM/KEMBALI, salinan dict buku untuk HAPUS, `"-"` untuk TAMBAH), dan `posisi` untuk HAPUS. Status lama disimpan sebagai teks karena `dict` buku ikut berubah setelah aksi.
2. **Alternatif yang tidak dipilih**: Queue tidak cocok karena membatalkan aksi terlama lebih dulu, bukan terbaru. Riwayat Linked List tidak dipakai sebagai stack karena bersifat permanen dan harus tetap utuh setelah Undo.
3. **Kompleksitas**: `push`, `pop`, `peek`, dan Undo semuanya O(1) karena hanya menyentuh satu ujung stack, berapa pun jumlah aksinya.
4. **Kendala dan solusi**: Undo tidak boleh memanggil F1/F4/F6 karena fitur itu merekam riwayat dan stack sehingga Undo bisa berulang tanpa henti. Solusinya memisahkan fungsi inti yang hanya mengubah data dari fungsi fitur yang mencatat.
5. **Bukti**: riwayat commit `feat/undo` dan commit hook F1/F4/F6, ditambah hasil unit test `tests/test_undo.py` (lima uji wajib a–e).

## 9. Addendum 4 — Antrean Pemesanan Buku dengan Queue (Tahap 4)

Anggota yang ingin membaca buku yang sedang Dipinjam mendaftar ke antrean buku itu. Setiap buku punya antrean sendiri berupa **Queue buatan sendiri** (`services/antrean.py`, wadah `collections.deque`) sehingga pemesan yang paling lama menunggu selalu dilayani lebih dulu (FIFO). Buku disebut "bisa dipinjam langsung" hanya jika statusnya Tersedia **dan** antreannya kosong.

### Fitur yang Sudah Ada (Q1–Q6)
- **Q1 · Modul Queue dan Antrean per Buku**: class `Queue` di `services/antrean.py` dengan operasi `enqueue`, `dequeue`, `front`, `is_empty`, `size`, ditambah `to_list()` untuk tampilan. Penampung: dictionary berpasangan kode buku → objek Queue. Fungsi bantu `jumlah_pemesan()` dan `bisa_dipinjam_langsung()` dipakai bersama oleh F4, F6, Q3, dan Q4.
- **Q2 · Pemeriksaan Antrean pada F4 dan F6**: F4 menolak peminjaman langsung buku Tersedia yang punya pemesan; pengembalian tetap normal dengan pesan tambahan jumlah pemesan; F6 menolak menghapus buku yang masih punya pemesan.
- **Q3 · Pesan Buku** (menu 22): mendaftarkan anggota ke antrean buku yang tidak bisa dipinjam langsung. Setiap pemesan adalah satu dict (`no_pesan`, `nama_pemesan`); nomor pesan global naik hanya saat pemesan berhasil masuk.
- **Q4 · Layani Pemesan** (menu 23): meminjamkan buku kepada pemesan terdepan. Status diperiksa sebelum `front()`; `dequeue()` hanya setelah petugas memilih `y` (pinjamkan) atau `t` (tidak jadi). Pilihan `y` mengubah status lewat fungsi inti `set_status_buku`, bukan F4.
- **Q5 · Catat Riwayat dan Kosongkan Stack Undo**: peminjaman dari antrean tercatat sebagai aksi `PINJAM_ANTREAN` (R2, R3, R4). Stack undo dikosongkan setiap antrean berubah (Q3 berhasil dan Q4 pilihan `y`) supaya entri undo lama tidak bisa menghapus buku yang masih punya pemesan.
- **Q6 · Lihat Antrean Pemesanan** (menu 24): menampilkan seluruh antrean dikelompokkan per buku, urut dari paling lama menunggu, memakai `to_list()` dan `front()` tanpa mengubah isi antrean.

### Kompleksitas Operasi
| Operasi | Struktur | Big-O |
|---|---|---|
| `enqueue` | deque di ujung belakang | O(1) |
| `dequeue` | deque di ujung depan | O(1) |
| `front` | deque di ujung depan | O(1) |
| cek `jumlah_pemesan` | atribut ukuran Queue | O(1) |

### Pembagian Tugas Tahap 4
| Anggota | GitHub | Tugas |
|---|---|---|
| M Affan Arriza Zamzami | `podajer` | Q5: dukungan aksi `PINJAM_ANTREAN` di `riwayat.py` (R2/R3/R4) + menu 22/23/24 |
| Kinantara Ridho A. | `arsyllxd` | Dokumentasi: fitur Q1–Q6, kompleksitas, dan pembagian tugas Tahap 4 |
| Yehudha Muman | `yehudhamuman-hub` | Q1: `services/antrean.py` (class Queue, penampung, fungsi bantu), Q3/Q4/Q6, unit test |
| Figo Alvaro | `fgal-max` | Q2: pemeriksaan antrean pada F4 (tolak pinjam, pesan tambahan saat kembali) |
| Apriliano Steniluciano Nabat | `aprilianonabat-bit` | Q2: pemeriksaan antrean pada F6 (tolak hapus buku berpemesan) |

### Catatan untuk Laporan Akhir
1. **Struktur dan alasan**: antrean pemesanan memakai Queue karena keadilan antrean berarti melayani pemesan terlama lebih dulu dan pemesan baru masuk dari belakang (FIFO). Satu antrean per buku agar pemesan buku lain tidak tertahan oleh buku yang belum dikembalikan.
2. **Alternatif yang tidak dipilih**: Stack akan melayani pemesan terbaru dan melanggar urutan; `list` dengan `pop(0)` berkompleksitas O(n) pada setiap dequeue, sedangkan `deque` O(1).
3. **Kompleksitas**: `enqueue`, `dequeue`, dan `front` O(1) karena hanya menyentuh ujung deque; cek jumlah pemesan O(1) dari ukuran Queue.
4. **Kendala dan solusi**: interaksi dengan Undo — entri undo lama bisa menghapus buku yang masih punya pemesan. Solusinya: stack undo dikosongkan setiap antrean berubah (Q3 sukses dan Q4 pilihan y). Import melingkar dihindari dengan arah import satu arah: modul antrean menerima daftar buku sebagai parameter.
5. **Bukti**: riwayat commit branch Tahap 4, hasil unit test antrean, dan enam uji wajib (a)–(f) Addendum 4.
