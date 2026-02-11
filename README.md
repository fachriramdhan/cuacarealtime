## **Bekasi Weather Control Room**

## 🏗️ Arsitektur & Mekanisme Kerja Sistem

Sistem ini terbagi menjadi tiga lapisan utama yang bekerja secara simultan:

### 1. Lapisan Pengambilan Data (Data Ingestion)

Setiap kali sistem (baik dashboard maupun logger) membutuhkan data, ia akan menghubungi API Satelit (Open-Meteo).

- **Koordinat Presisi**: Sistem menggunakan koordinat lintang dan bujur spesifik untuk 12 kecamatan di Bekasi agar data tidak bersifat umum (skala kota), melainkan skala lokal kecamatan.
- **Filter Presipitasi (Akurasi BMKG)**: Berbeda dengan aplikasi cuaca standar, sistem ini tidak langsung percaya pada "kode cuaca". Sistem memeriksa volume curah hujan dalam milimeter (mm). Jika curah hujan mm, sistem akan dipaksa menampilkan "Berawan" agar sinkron dengan pengamatan visual BMKG.

### 2. Lapisan Visual Real-Time (The Dashboard)

Lapisan ini adalah apa yang Anda lihat di browser Safari/Chrome.

- **Background Fetching**: Menggunakan JavaScript `fetch`, browser "bertanya" ke server Python setiap 3 detik.
- **Partial Update**: Hanya angka suhu dan ikon yang berubah. Halaman tidak di-refresh sepenuhnya (tidak berkedip).
- **Predictive Timeline**: Selain data saat ini, sistem menarik data `hourly` untuk mengekstrak 5 titik waktu ke depan, memberikan gambaran singkat bagi analis mengenai tren cuaca mendatang.

### 3. Lapisan Intelegensi Data (The Smart Logger)

Ini adalah bagian terpenting untuk rencana **Analisis Model Banjir** Anda. Daripada mencatat data secara membabi buta, logger menggunakan logika **Deteksi Perubahan (Change Detection)**:

- **Memory Tracking**: Server menyimpan "keadaan terakhir" (suhu, hujan, kondisi) dari 12 kecamatan di dalam memori RAM Mac Anda.
- **Comparison Logic**: Setiap 10 detik, logger mengambil data baru dan membandingkannya dengan data di memori.
- **Selective Writing**:
- Jika data **SAMA** (misal: suhu tetap ): Logger diam dan tidak menulis apa pun ke CSV.
- Jika data **BERUBAH** (misal: suhu naik jadi atau hujan turun): Logger langsung menulis baris baru ke `database_cuaca_bekasi.csv` lengkap dengan `Unique ID` dan `Timestamp`.

---

## 📊 Alur Kerja Data untuk Analisis Model

Berikut adalah bagaimana data tersebut mengalir dari langit hingga menjadi bahan analisis :

1. **Satelit** mendeteksi perubahan awan/suhu di atas Bekasi.
2. **Server Flask** menangkap perubahan tersebut melalui request API.
3. **Logger** mendeteksi bahwa data baru berbeda dengan data 10 detik yang lalu.
4. **CSV** diperbarui secara otomatis. File CSV ini menjadi "Log Kejadian" yang sangat bersih (tidak ada data duplikat yang tidak berguna).
5. **Analis (Anda)** nantinya tinggal memasukkan file CSV ini ke model Machine Learning (seperti regresi linear atau LSTM) untuk melihat seberapa cepat perubahan curah hujan memicu pola banjir.

---
