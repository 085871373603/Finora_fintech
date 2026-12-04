# Finora FinTech — Kivy Android Shell

Finora adalah prototipe aplikasi FinTech berbasis Kivy yang **tetap dapat dipakai tanpa server atau database**. Proyek ini menyiapkan antarmuka dan adaptor HTTPS untuk integrasi server PHP + MySQL pada tahap berikutnya.

## Fitur yang tersedia

- Dashboard saldo, pemasukan, dan pengeluaran dengan **data sintetis/demo**.
- Halaman aktivitas dan formulir untuk menambah transaksi simulasi (hanya di memori; tidak tersimpan setelah aplikasi ditutup).
- Halaman Integrasi untuk mengisi URL API dan Client ID, menyimpan konfigurasi non-rahasia, serta menguji `GET /health`.
- Workflow GitHub Actions untuk membangun APK Android debug dan mengunggah APK sebagai artifact.
- Workflow pemeriksaan Python dan unit test untuk validasi URL serta penyimpanan konfigurasi.

## Status ruang lingkup

Aplikasi ini adalah **cangkang/demo**, bukan aplikasi perbankan atau dompet digital siap produksi. Tidak ada transaksi finansial, transfer, pembayaran, login nasabah, atau integrasi bank sungguhan. Tidak ada server maupun MySQL yang dibutuhkan untuk menjalankan mode demo.

## Struktur proyek

```text
.
├── .github/workflows/
│   ├── android-build.yml
│   └── python-checks.yml
├── finora/
│   ├── api_client.py
│   ├── demo_data.py
│   ├── security.py
│   ├── settings.py
│   └── ui.py
├── tests/
│   └── test_security_settings.py
├── buildozer.spec
├── main.py
└── requirements.txt
```

## Menjalankan di komputer

Gunakan Linux, macOS, atau Windows dengan WSL2. Python 3.11 disarankan untuk pengembangan lokal.

```bash
python -m venv .venv
# Linux/macOS/WSL
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

## Membangun APK melalui GitHub

1. Ekstrak ZIP proyek.
2. Buat repository baru di GitHub.
3. Unggah seluruh isi folder proyek ke repository (termasuk folder `.github/workflows`).
4. Buka tab **Actions**. Workflow `Build Finora Android APK` akan berjalan setelah push; workflow juga bisa dijalankan manual melalui **Run workflow**.
5. Setelah proses selesai, buka hasil run dan unduh artifact `finora-android-debug-apk`.

Build Android menggunakan Buildozer dan GitHub Action `ArtemSBulgakov/buildozer-action@v1`. Build pertama dapat memerlukan waktu lebih lama karena Android SDK/NDK dan dependensi perlu disiapkan.

## Konfigurasi koneksi API

Buka **Integrasi** dan masukkan:

- **Alamat dasar API**: URL HTTPS server, misalnya `https://api.domainanda.com`.
- **Client ID**: identitas aplikasi yang diberikan oleh backend (opsional untuk shell ini).
- **Access token**: token uji berumur pendek bila backend memerlukannya. Token dikosongkan setelah uji koneksi dan tidak disimpan.

Tombol **Simpan konfigurasi** hanya menyimpan URL dan Client ID ke direktori privat aplikasi. Tombol **Uji koneksi** memanggil `GET https://alamat-api/health` dengan verifikasi sertifikat TLS aktif, timeout, dan tanpa mengikuti redirect. Bila belum ada server, aplikasi tetap bekerja dalam mode demo.

## Prinsip keamanan yang diterapkan

1. **Jangan pernah menghubungkan APK langsung ke MySQL.** Gunakan backend API (misalnya PHP) sebagai satu-satunya lapisan yang berkomunikasi dengan database.
2. Kredensial MySQL (host, username, password) hanya boleh berada di server, bukan di source code, APK, atau konfigurasi aplikasi Android.
3. HTTPS wajib. HTTP biasa ditolak, termasuk endpoint localhost. Untuk pengembangan, gunakan endpoint HTTPS yang sah.
4. Verifikasi sertifikat TLS tidak dimatikan. Tidak ada opsi `verify=False`.
5. Token akses tidak ditulis ke disk, tidak dimasukkan ke log, dan hanya dipakai saat pengujian koneksi saat ini.
6. Pengaturan URL dan Client ID disimpan dalam direktori privat aplikasi dan ditulis secara atomik.
7. Data demo hanya berada dalam memori dan bukan catatan transaksi riil.

### Catatan sebelum produksi

Form ini hanya menguji endpoint kesehatan API. Sebelum digunakan dengan data keuangan nyata, backend dan aplikasi perlu ditambah autentikasi pengguna, OAuth 2.0 Authorization Code + PKCE atau mekanisme setara, token berumur pendek, refresh token yang disimpan melalui Android Keystore, otorisasi per pengguna, audit log server, rate limiting, proteksi replay, enkripsi data sensitif, kebijakan logout, serta pengujian keamanan independen. Implementasi tersebut **belum termasuk** dalam prototipe lomba ini.

## Pengujian lokal

```bash
python -m compileall -q main.py finora tests
python -m unittest discover -s tests -v
```

## Referensi teknis

- Kivy — Android packaging: https://kivy.org/doc/stable/guide/packaging-android.html
- Buildozer — https://buildozer.readthedocs.io/en/stable/
- Buildozer GitHub Action — https://github.com/ArtemSBulgakov/buildozer-action
