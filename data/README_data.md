# Dokumentasi Dataset — UCI Nursery

## 1. Sumber & Sitasi Resmi
- **Nama Dataset:** Nursery Database
- **Pembuat Asli:** Vladislav Rajkovič dkk. (13 pakar domain)
- **Donor ke UCI:** Marko Bohanec & Blaž Zupan (Juni 1997)
- **Tautan Resmi:** https://archive.ics.uci.edu/dataset/76/nursery
- **DOI:** https://doi.org/10.24432/C5P88W
- **Lisensi & Ketentuan Pemanfaatan:** CC BY 4.0 (UCI Machine Learning Repository). Pada proyek KOM1327 ini, dataset **hanya digunakan untuk tujuan akademik**. Aturan sistem pakar yang dibuat merupakan prototipe akademik mahasiswa dan bukan aturan kebijakan resmi.

## 2. Berkas di Folder `data/`
- `nursery.data`: Data utama berformat CSV tanpa header (12.960 baris instansi valid + 1 baris kosong di akhir).
- `nursery.names`: Dokumentasi asli dataset, struktur konsep DEX, dan statistik distribusi kelas.
- `nursery.c45-names`: Spesifikasi nama kelas dan nilai atribut format C4.5.

## 3. Catatan Audit & Pra-pemrosesan Data
1. **Total Instansi:** 12.960 baris ($3 \times 5 \times 4 \times 4 \times 3 \times 2 \times 3 \times 3$), tanpa *missing values*.
2. **Pembersihan Baris Kosong:** Abaikan baris kosong terakhir saat memuat `nursery.data`.
3. **Konsistensi Nilai Atribut `social`:** Di `nursery.names` tertulis `non-prob`, namun nilai aktual di `nursery.data` dan `nursery.c45-names` adalah `nonprob` (tanpa tanda hubung). Gunakan `nonprob` sebagai nilai kanonik.
