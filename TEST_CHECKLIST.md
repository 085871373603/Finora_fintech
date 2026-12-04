# Finora — Checklist Verifikasi Lomba

Gunakan checklist ini setelah source diunggah dan APK dihasilkan oleh GitHub Actions.

## Pemeriksaan otomatis yang sudah dijalankan pada source

- [x] Seluruh file Python lolos `compileall`.
- [x] Unit test validasi konfigurasi dan keamanan API lulus.
- [x] HTTP biasa ditolak sebelum request jaringan dibuat.
- [x] Request API mewajibkan verifikasi TLS, timeout, dan menolak redirect.
- [x] File konfigurasi tidak menyimpan token atau password.
- [x] URL yang mengandung user-info, query, atau fragment ditolak.

## Pengujian manual di perangkat Android

- [ ] APK dari artifact GitHub berhasil diunduh dan diinstal.
- [ ] Aplikasi terbuka tanpa server/API tersedia.
- [ ] Dashboard demo tampil dan navigasi Ringkasan/Aktivitas/Integrasi bekerja.
- [ ] Transaksi demo bisa ditambah dan tampil pada daftar aktivitas.
- [ ] Aplikasi tetap bisa digunakan setelah koneksi internet dimatikan.
- [ ] URL HTTP ditolak pada halaman Integrasi.
- [ ] URL HTTPS dapat disimpan tanpa token.
- [ ] Tombol uji koneksi menampilkan status gagal yang aman saat API belum tersedia.
- [ ] Token yang dimasukkan dikosongkan setelah pengujian dan tidak muncul pada file konfigurasi.
- [ ] Setelah aplikasi ditutup dan dibuka lagi, konfigurasi URL/Client ID tetap ada tetapi transaksi demo kembali ke data awal.

## Kriteria penerimaan integrasi server di tahap berikutnya

- [ ] Backend menyediakan endpoint HTTPS `GET /health`.
- [ ] Backend melakukan autentikasi dan otorisasi di sisi server.
- [ ] Akses MySQL hanya dari backend, tidak dari APK.
- [ ] Token produksi dikelola melalui flow autentikasi yang aman dan Android Keystore.
- [ ] Log audit, rate limit, validasi input, serta pengujian keamanan backend disiapkan.

**Catatan:** APK belum dibangun atau diuji pada perangkat pada saat paket ZIP ini dibuat. Pengujian UI Android dan hasil Buildozer harus dikonfirmasi dari GitHub Actions dan perangkat fisik.
