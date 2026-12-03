# Project Knowledge Base — Proyek Akhir KOM1327 (Topik 3)
## Sistem Pakar Berbasis Aturan dan Inferensi Logis

> **Dokumen ini adalah _Single Source of Truth_ proyek** yang merangkum seluruh ketentuan resmi dari `Panduan_Proyek_Akhir_KOM1327.pdf` (khusus **Topik 3**), identitas & pembagian peran **Kelompok 17**, audit dataset UCI Nursery, spesifikasi **Knowledge Base 15 aturan (`R1`–`R15`)**, rancangan mesin inferensi, kasus uji, dan rubrik penilaian.

---

## 1. Identitas Proyek & Kelompok

| Item | Detail |
| :--- | :--- |
| **Mata Kuliah** | Kecerdasan Buatan (`KOM1327`) — Prodi Ilmu Komputer, IPB University |
| **Tahun Akademik** | 2026/2027 |
| **Topik** | **Topik 3:** Sistem Pakar Berbasis Aturan dan Inferensi Logis |
| **CLO Terkait** | **CLO3** (Representasi Pengetahuan & Inferensi) & **CLO6** (Integrasi Proyek AI) |
| **Kelompok** | Kelompok 17 (4 Mahasiswa) |
| **Periode Pengerjaan** | 26 November – 12 Desember 2026 (17 hari kalender / 3 pekan aktivitas) |
| **Batas Akhir Pengumpulan** | **Sabtu, 12 Desember 2026, pukul 23.59 WIB** |
| **Repositori** | `https://github.com/rafaelatantya/Project-AI-3` |

### Pembagian Peran Kelompok (Sesuai Bagian 13 Panduan)
> **Aturan Peran:** Pembagian ini bersifat **peran utama**, bukan pemisahan tanggung jawab mutlak. Setiap anggota wajib terlibat dalam peninjauan kode, laporan, dan presentasi serta mampu menjelaskan keseluruhan solusi (kode, perhitungan/inferensi, hasil) secara individual saat diuji dosen.

| Peran | Nama | NIM | Peran Utama |
| :---: | :--- | :---: | :--- |
| **A** | Azalia Noverizqy Aqila Pramono | `M0403241123` | Formulasi masalah, tinjauan metode, perancangan aturan & eksperimen |
| **B** | Nadya Shafwah Rizalti | `M0403241007` | Pengumpulan/persiapan data UCI Nursery, audit atribut, representasi input fakta |
| **C** | Rafael Federico Atantya | `M0403241108` | Implementasi algoritme utama (*Forward Chaining* mandiri + pengayaan), pengujian, reproduksibilitas |
| **D** | Ferdy Alfalah | `M0403241097` | Evaluasi, visualisasi, analisis hasil/keterbatasan, dan integrasi dokumentasi (laporan & slide) |

---

## 2. Aturan Umum Proyek & Larangan Keras (Dari PDF Panduan)

### Ketentuan Umum Wajib
1. **Lingkungan Eksekusi:** Python melalui **Jupyter Notebook / Google Colab**, harus dapat dijalankan ulang dari awal sampai akhir (*Restart & Run All*) dengan instruksi library, `random seed`, lokasi data, dan penjelasan keluaran.
2. **Aturan Library vs Implementasi Mandiri:** Library Python diperbolehkan untuk pengolahan data dan visualisasi, **KECUALI** mesin inferensi **Forward Chaining** yang **WAJIB diimplementasikan sendiri** (dilarang memakai library expert system siap pakai).
3. **7 Elemen Wajib Proyek:**
   - **(a)** Formulasi masalah & representasi input–output
   - **(b)** Justifikasi metode
   - **(c)** Implementasi Python
   - **(d)** Eksperimen pembanding atau analisis parameter
   - **(e)** Evaluasi
   - **(f)** Interpretasi kesalahan & keterbatasan
   - **(g)** Dokumentasi kontribusi anggota
4. **Aplikasi Web/Mobile:** **Tidak diwajibkan.** Notebook yang dapat dieksekusi ulang + demonstrasi metode sudah memadai.
5. **Penggunaan AI Generatif:** Wajib diungkapkan secara transparan pada laporan dan log kontribusi. Semua anggota wajib memahami penuh kode dan hasilnya.

### Batasan Akademik, Data, & Etika (WAJIB DIPATUHI)
- **Tujuan Akademik Saja:** Dataset UCI Nursery hanya digunakan untuk tujuan akademik; cantumkan sumber, versi/tautan, langkah pengolahan, dan lisensi (`CC BY 4.0`).
- **Bukan Kebijakan Resmi:** Aturan IF–THEN yang disusun adalah **prototipe akademik buatan mahasiswa**, **BUKAN** aturan kebijakan resmi pemerintah/sekolah maupun aturan asli dataset.
- **Larangan Klaim Validasi Kebijakan:** Perbandingan output sistem dengan label asli UCI Nursery **diperbolehkan** untuk analisis perilaku/cakupan aturan, tetapi **TIDAK BOLEH** disajikan sebagai validasi aturan kebijakan asli.
- **Larangan Klaim Tanpa Uji:** Tidak boleh mengklaim hasil/angka yang belum diuji langsung di kode.
- **Keadilan & Mitigasi Bias (`parents`):** Prototipe tidak menggunakan atribut subjektif prestise/status pekerjaan orang tua (`parents`) sebagai penentu prioritas, melainkan berfokus pada indikator objektif kesejahteraan anak (`health`, `has_nurs`, `finance`, `housing`, `social`, `form`, `children`).
- **Kejujuran Epistemik (`undecided`):** Kasus di luar cakupan 15 aturan tidak dipaksa masuk ke aturan *catch-all*, melainkan menghasilkan status **`undecided`** untuk peninjauan manusia (*human-in-the-loop*).

---

## 3. Panduan & Syarat Wajib Khusus Topik 3

### Tujuan Topik 3
Mengubah pengetahuan domain sederhana menjadi fakta dan aturan, menerapkan inferensi berbasis logika, serta menelusuri alasan suatu kesimpulan diperoleh (*traceability*).

### 4 Tugas & Eksperimen Wajib Topik 3
1. **Skema Klasifikasi & Etika:** Tetapkan klasifikasi rekomendasi/prioritas pada skenario pendidikan yang disederhanakan dan jelaskan konteks etiknya.
2. **Basis Pengetahuan (10–15 Aturan):** Susun **10–15 aturan IF–THEN** dan fakta input dalam notasi proposisional/predikat sederhana; tampilkan *Knowledge Base* secara lengkap.
3. **Mesin Inferensi Mandiri:** Implementasikan **Forward Chaining sendiri**; **Backward Chaining** bersifat pengayaan opsional.
4. **Trace & Pengujian Kasus Kritis:** Tunjukkan *trace* inferensi lengkap untuk **minimal 5 kasus**, dan **wajib menguji** aturan yang:
   - saling **berkonflik**,
   - **tidak terpenuhi** (*unmatched*), dan
   - **tidak dapat memberikan keputusan** (*undecided* / fakta tidak lengkap).

### Evaluasi & Analisis Wajib Topik 3
- Kebenaran inferensi terhadap *test cases* yang dirancang (*deductive soundness*).
- Cakupan aturan (*rule coverage* pada dataset UCI Nursery).
- Konsistensi keputusan (termasuk ketahanan terhadap konflik & pengacakan urutan aturan).
- Kemampuan menjelaskan jejak aturan (*HOW trace* & *WHY-NOT diagnostics*).
- Analisis keterbatasan sistem pakar berbasis aturan (*brittleness*, *knowledge acquisition bottleneck*, ketidakmampuan menangani ketidakpastian probabilistik).

---

## 4. Jadwal, 5 Deliverables Wajib, & Rubrik Penilaian

### Jadwal Tonggak Capaian
| Tahap | Tanggal | Output Wajib |
| :--- | :--- | :--- |
| **Pekan 1: Desain** | 26–30 Nov 2026 | Pemilihan topik, pembagian peran, problem statement, eksplorasi data, rancangan metode & eksperimen (**Proposal Ringkas 1–2 halaman**) |
| **Pekan 2: Implementasi** | 1–6 Des 2026 | Notebook implementasi awal, pengujian fungsional, hasil baseline, bukti eksperimen pertama |
| **Pekan 3: Evaluasi & Finalisasi** | 7–12 Des 2026 | Eksperimen final, analisis hasil, laporan, kode, presentasi, demo |

### 5 Komponen Wajib Pengumpulan Akhir (Satu Folder / Repo)
1. **Laporan Proyek** (disarankan **6–10 halaman** di luar lampiran): latar belakang & tujuan, problem formulation, data & preprocessing, metode & justifikasi, rancangan eksperimen, hasil, analisis kesalahan & keterbatasan, etika, kesimpulan, referensi.
2. **Notebook Python** (`notebooks/topik3_sistem_pakar.ipynb`): *end-to-end executable*, instruksi library, `random seed`, lokasi data, penjelasan keluaran.
3. **Data / Instansi Input** (`data/`): dataset UCI Nursery + `README_data.md` / skrip persiapan agar eksperimen dapat direproduksi.
4. **Slide Presentasi** (disarankan **8–12 slide**) + **Demo Singkat**: memperlihatkan input, proses inti algoritme, output (*trace*), dan evaluasi.
5. **Log Kontribusi** (`docs/log_kontribusi.md`): tugas & bukti kerja setiap anggota + pernyataan pengungkapan AI generatif.

### Rubrik Penilaian (Bobot PBL = 40% Nilai Mata Kuliah)
| Aspek | Bobot | Indikator Utama |
| :--- | :---: | :--- |
| Formulasi masalah | 20% | Tujuan, ruang lingkup, input–output, batasan, relevansi pendekatan AI jelas |
| Pemilihan metode & implementasi | 25% | Justifikasi metode; pipeline Python benar, terstruktur, dapat dijalankan, terdokumentasi |
| Evaluasi & analisis | 25% | Pengujian sesuai metode, pembandingan valid, interpretasi hasil & keterbatasan |
| Komunikasi | 15% | Laporan/presentasi sistematis, visualisasi/demo relevan, argumentasi berbasis bukti |
| Kolaborasi & etika | 15% | Kontribusi seimbang, pemahaman anggota, sitasi, penggunaan AI bertanggung jawab |

---

## 5. Spesifikasi Dataset UCI Nursery (Hasil Audit Repo)

- **Sumber Resmi:** Bohanec, M., & Zupan, B. (1997). *Nursery* [Dataset]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/76/nursery (DOI: `10.24432/C5P88W`)
- **Berkas Lokal:** `data/nursery.data`, `data/nursery.names`, `data/nursery.c45-names`, `data/README_data.md`
- **Jumlah Instansi:** **12.960 baris valid** (ruang Kartesian penuh $3 \times 5 \times 4 \times 4 \times 3 \times 2 \times 3 \times 3$, 0 *missing values*).
- **Temuan Audit Penting (Wajib Ditangani di Parser):**
  1. `nursery.data` memiliki **1 baris kosong di akhir** (baris 12.961) → wajib di-skip saat parsing.
  2. Nilai atribut `social` di `nursery.names` tertulis `non-prob`, tetapi nilai aktual di `nursery.data` dan `nursery.c45-names` adalah **`nonprob`** (tanpa tanda hubung) → gunakan `nonprob` sebagai bentuk kanonik.
  3. Distribusi label asli sangat timpang: `not_recom` (4.320 / 33,33%), `priority` (4.266 / 32,92%), `spec_prior` (4.044 / 31,20%), `very_recom` (328 / 2,53%), `recommend` (2 / 0,015%).
  4. `health = not_recom` bersifat veto mutlak (100% dari 4.320 baris berlabel `not_recom`).

### 8 Atribut Input (Notasi Predikat `atribut(nilai)`)
| Atribut | Nilai Valid di `nursery.data` | Dipakai di Aturan `R1`–`R15`? |
| :--- | :--- | :---: |
| `parents` | `usual`, `pretentious`, `great_pret` | Tidak (mitigasi bias sosial-pekerjaan) |
| `has_nurs` | `proper`, `less_proper`, `improper`, `critical`, `very_crit` | Ya (`R4`, `R5`) |
| `form` | `complete`, `completed`, `incomplete`, `foster` | Ya (`R7`) |
| `children` | `1`, `2`, `3`, `more` | Ya (`R7`) |
| `housing` | `convenient`, `less_conv`, `critical` | Ya (`R6`, `R8`) |
| `finance` | `convenient`, `inconv` | Ya (`R6`, `R8`) |
| `social` | `nonprob`, `slightly_prob`, `problematic` | Ya (`R7`, `R8`) |
| `health` | `recommended`, `priority`, `not_recom` | Ya (`R1`, `R2`, `R3`) |

### Skema Kelas Output Disederhanakan (4 Keputusan + 1 Status Diagnostik)
1. `keputusan(not_recom)` — Tidak direkomendasikan (veto kesehatan)
2. `keputusan(spec_prior)` — Prioritas khusus (darurat pengasuhan + medis / kerentanan tinggi)
3. `keputusan(priority)` — Prioritas reguler (butuh dukungan asuh / medis / sosial-ekonomi)
4. `keputusan(recommend)` — Rekomendasi reguler (sehat, pengasuhan memadai, keluarga stabil; menggabungkan konsep `recommend` + `very_recom`)
5. `status(undecided)` — Kasus abu-abu / fakta tidak lengkap di luar cakupan 15 aturan (eskalasi review manusia)

---

## 6. Spesifikasi Knowledge Base Sistem Pakar (`R1`–`R15`)

Struktur **Hierarkis 2 Lapisan** (terinspirasi dekomposisi konsep DEX): **8 aturan Lapisan 1** (menurunkan fakta antara hingga 2 tahap) + **7 aturan Lapisan 2** (menurunkan keputusan akhir).

| ID | Lapis | Aturan IF–THEN | Salience | Specificity |
| :---: | :---: | :--- | :---: | :---: |
| **R1** | L1 | `IF health(not_recom) THEN status_kesehatan(ditolak)` | 100 | 1 |
| **R2** | L1 | `IF health(priority) THEN status_kesehatan(butuh_perhatian)` | 85 | 1 |
| **R3** | L1 | `IF health(recommended) THEN status_kesehatan(layak)` | 80 | 1 |
| **R4** | L1 | `IF (has_nurs(critical) OR has_nurs(very_crit)) THEN kondisi_asuh(darurat)` | 85 | 1 |
| **R5** | L1 | `IF (has_nurs(proper) OR has_nurs(less_proper)) THEN kondisi_asuh(memadai)` | 75 | 1 |
| **R6** | L1 | `IF finance(inconv) AND (housing(critical) OR housing(less_conv)) THEN tekanan_ekonomi(tinggi)` | 80 | 2 |
| **R7** | L1 | `IF tekanan_ekonomi(tinggi) AND (social(problematic) OR form(incomplete) OR form(foster) OR children(3) OR children(more)) THEN kerentanan_keluarga(tinggi)` | 80 | 2 |
| **R8** | L1 | `IF finance(convenient) AND (housing(convenient) OR housing(less_conv)) AND (social(nonprob) OR social(slightly_prob)) THEN kerentanan_keluarga(rendah)` | 70 | 3 |
| **R9** | L2 | `IF status_kesehatan(ditolak) THEN keputusan(not_recom)` | **100** | 1 |
| **R10** | L2 | `IF status_kesehatan(butuh_perhatian) AND kondisi_asuh(darurat) THEN keputusan(spec_prior)` | **95** | 2 |
| **R11** | L2 | `IF status_kesehatan(layak) AND kondisi_asuh(darurat) AND kerentanan_keluarga(tinggi) THEN keputusan(spec_prior)` | **95** | 3 |
| **R12** | L2 | `IF status_kesehatan(layak) AND kondisi_asuh(darurat) THEN keputusan(priority)` | **80** | 2 |
| **R13** | L2 | `IF (status_kesehatan(layak) OR status_kesehatan(butuh_perhatian)) AND kerentanan_keluarga(tinggi) THEN keputusan(priority)` | **80** | 2 |
| **R14** | L2 | `IF status_kesehatan(butuh_perhatian) AND kondisi_asuh(memadai) THEN keputusan(priority)` | **75** | 2 |
| **R15** | L2 | `IF status_kesehatan(layak) AND kondisi_asuh(memadai) AND kerentanan_keluarga(rendah) THEN keputusan(recommend)` | **65** | 3 |

### Profil Empiris Target KB `R1`–`R15` (Pada 12.960 Instansi UCI Nursery)
- **Cakupan Aturan (*Rule Coverage*):** 10.848 / 12.960 (**83,70%**)
- **Distribusi Keputusan (Salience + Specificity):** `not_recom` = 4.320 (33,33%), `priority` = 3.936 (30,37%), `spec_prior` = 2.208 (17,04%), `recommend` = 384 (2,96%), `undecided` = 2.112 (16,30%)
- **Kasus Konflik Terdeteksi:** 960 instansi (7,41%) memicu $>1$ aturan keputusan berbeda (mis. `R11` vs `R12`/`R13`, atau `R10` vs `R13`).

---

## 7. Rancangan Mesin Inferensi, Kasus Uji, & Eksperimen Pembanding

### Arsitektur Mesin Inferensi
1. **Forward Chaining Utama (Mandiri):** *Agenda-Driven Indexed Forward Chaining* (terinspirasi Dowling–Gallier + Alpha Fact Index, kompleksitas linear $O(N+K)$).
2. **Baseline Pembanding FC:** *Naive Iterative Scan Forward Chaining* ($O(R^2 \cdot P)$).
3. **Resolusi Konflik Hierarkis:** `Refractoriness` → `Salience` → `Specificity` → `Recency (LEX)` → `Rule Order`. Dibandingkan dengan baseline `Rule Ordering (First-Match)` dan `Specificity-Only`.
4. **Pengayaan Opsional:** *Memoized Goal-Driven Backward Chaining* dengan *cycle detection* (`active_goals`) & *short-circuit evaluation*.
5. **Dual-Mode Explanation:** `HOW Trace` (iterasi, conflict set, aturan terpicu, fakta baru, konflik) + `WHY-NOT Diagnostics` (laporan premis kurang pada aturan terdekat saat `undecided`).

### 7 Kasus Uji Wajib (`TC-01` s.d. `TC-07`)
| Kode | Skenario | Output Harapan | Fokus Validasi |
| :---: | :--- | :---: | :--- |
| **TC-01** | Normal — Rekomendasi Reguler | `recommend` | Rantai `R3, R5, R8 -> R15` |
| **TC-02** | Rantai 3 Tahap — Prioritas Reguler | `priority` | *Multi-step chaining* `R3, R6 -> R7 -> R13` |
| **TC-03** | Darurat Asuh & Medis | `spec_prior` | Rantai `R2, R4, R8 -> R10` |
| **TC-04** | Veto Kelayakan Kesehatan | `not_recom` | Veto `R9` (Salience 100) mengalahkan faktor darurat lain |
| **TC-05** | **Konflik Aturan** (`R11` vs `R12`/`R13`) | `spec_prior` | Deteksi konflik & keunggulan *Salience + Specificity* atas *Rule Ordering* |
| **TC-06** | **Aturan Tidak Terpenuhi (*Grey-Zone*)** | `undecided` | `has_nurs(improper)` tidak memicu `R4`/`R5` + uji *WHY-NOT Diagnostics* |
| **TC-07** | **Fakta Input Tidak Lengkap** | `undecided` | Tanpa `health` & `has_nurs`, `R6->R7` jalan, L2 tidak terpicu |

### 3 Eksperimen Pembanding Wajib
1. **Eksperimen 1 (Efisiensi Engine):** *Naive Iterative FC* vs *Agenda-Driven Indexed FC* pada 12.960 instansi (jumlah evaluasi premis, iterasi, waktu eksekusi, verifikasi kesamaan output 100%).
2. **Eksperimen 2 (Resolusi Konflik & Order-Invariance):** *Rule Ordering* vs *Specificity-Only* vs *Hierarchical Salience + Specificity + Recency* pada 960 kasus konflik + uji pengacakan urutan aturan.
3. **Eksperimen 3 (Pengayaan):** *Forward Chaining* vs *Memoized Backward Chaining* pada query tunggal (`keputusan(spec_prior)?`, `keputusan(not_recom)?`).

---

## 8. Status Progres Repositori Saat Ini

| Komponen | Lokasi File | Status |
| :--- | :--- | :---: |
| Panduan Resmi PDF | `docs/Panduan_Proyek_Akhir_KOM1327.pdf` | Selesai |
| Dataset & Dokumentasi Data | `data/nursery.data`, `data/README_data.md` | Selesai |
| Rancangan & Kajian Metode | `docs/progress_report_problem_dan_metode.md` | Selesai |
| Diagram Arsitektur | `docs/diagram_arsitektur_simple.svg` | Selesai |
| Project Knowledge Base | `docs/PROJECT_KNOWLEDGE_BASE.md` | Selesai |
| Notebook Implementasi Python | `notebooks/topik3_sistem_pakar.ipynb` | **Belum** |
| Daftar Dependensi | `requirements.txt` | **Belum** |
| Proposal Ringkas (1–2 hal.) | `docs/proposal_ringkas.pdf` | **Belum** |
| Laporan Akhir (6–10 hal.) | `docs/laporan_proyek.pdf` | **Belum** |
| Slide Presentasi (8–12 slide) | `docs/presentasi.pptx` / `.pdf` | **Belum** |
| Log Kontribusi & Pengungkapan AI | `docs/log_kontribusi.md` | **Belum** |
