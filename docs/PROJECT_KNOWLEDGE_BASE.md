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
| `parents` | `usual`, `pretentious`, `great_pret` | Tidak (dikecualikan di Tree B untuk mitigasi bias sosial-pekerjaan) |
| `has_nurs` | `proper`, `less_proper`, `improper`, `critical`, `very_crit` | Ya (`R4`, `R5`) |
| `form` | `complete`, `completed`, `incomplete`, `foster` | Tidak (IG rendah `0,0053` pada Decision Tree ID3) |
| `children` | `1`, `2`, `3`, `more` | Tidak (IG rendah `0,0117` pada Decision Tree ID3) |
| `housing` | `convenient`, `less_conv`, `critical` | Ya (`R7`, `R8`) |
| `finance` | `convenient`, `inconv` | Ya (`R7`, `R8`) |
| `social` | `nonprob`, `slightly_prob`, `problematic` | Ya (`R6`, `R11`, `R14`) |
| `health` | `recommended`, `priority`, `not_recom` | Ya (`R1`, `R2`, `R3`) |

### Skema Kelas Output Disederhanakan (4 Keputusan + 1 Status Diagnostik)
1. `keputusan(not_recom)` — Tidak direkomendasikan (veto kesehatan)
2. `keputusan(spec_prior)` — Prioritas khusus (darurat pengasuhan + medis / sosial bermasalah)
3. `keputusan(priority)` — Prioritas reguler (dukungan asuh / medis / ekonomi tertekan / sosial bermasalah)
4. `keputusan(recommend)` — Rekomendasi reguler (sehat, pengasuhan memadai, sosial & ekonomi stabil; menggabungkan konsep `recommend` + `very_recom`)
5. `status(undecided)` — Cabang ambigu (Purity Decision Tree $< 70\%$) / fakta tidak lengkap di luar cakupan 15 aturan (eskalasi review manusia)

---

## 6. Spesifikasi Knowledge Base Sistem Pakar (`R1`–`R15` — Ekstraksi Decision Tree ID3 & Quinlan 1987)

Aturan tidak ditulis berdasarkan intuisi semata, melainkan diekstrak secara *offline* dari **Decision Tree ID3 (Entropy & Information Gain)** pada 7 atribut objektif (Tree B: *Fairness-Aware*, tanpa `parents`), lalu ditransformasikan menggunakan metode **Quinlan (1987)**: *Sub-tree Refactoring* (**8 aturan Lapis 1** fakta antara), *Confidence-Threshold Pruning* ($\tau = 70\%$), dan *Condition Dropping* (**7 aturan Lapis 2** keputusan dengan *Salience* berbasis *Purity*).

| ID | Lapis | Aturan IF–THEN | Dasar DT (Support / Purity) | Salience | Specificity |
| :---: | :---: | :--- | :--- | :---: | :---: |
| **R1** | L1 | `IF health(not_recom) THEN status_kesehatan(ditolak)` | Root Split (`IG=0,9588`) | 100 | 1 |
| **R2** | L1 | `IF health(priority) THEN status_kesehatan(prioritas_medis)` | Root Split (`IG=0,9588`) | 85 | 1 |
| **R3** | L1 | `IF health(recommended) THEN status_kesehatan(layak)` | Root Split (`IG=0,9588`) | 80 | 1 |
| **R4** | L1 | `IF (has_nurs(critical) OR has_nurs(very_crit)) THEN kondisi_asuh(darurat)` | Level-1 Split (`IG=0,2898–0,3602`) | 85 | 1 |
| **R5** | L1 | `IF (has_nurs(proper) OR has_nurs(less_proper)) THEN kondisi_asuh(memadai)` | Level-1 Split (Ekuivalen 100%) | 75 | 1 |
| **R6** | L1 | `IF (social(nonprob) OR social(slightly_prob)) THEN kondisi_sosial(stabil)` | Level-2 Split (Ekuivalen 100%) | 75 | 1 |
| **R7** | L1 | `IF housing(convenient) AND finance(convenient) THEN kondisi_ekonomi(stabil)` | Level-3 Split cabang `recommend` | 70 | 2 |
| **R8** | L1 | `IF (housing(less_conv) OR housing(critical) OR finance(inconv)) THEN kondisi_ekonomi(tertekan)` | Komplemen `R7` cabang `priority` | 70 | 1 |
| **R9** | L2 | `IF status_kesehatan(ditolak) THEN keputusan(not_recom)` | 4.320 · **100,00%** | **100** | 1 |
| **R10** | L2 | `IF status_kesehatan(prioritas_medis) AND kondisi_asuh(darurat) THEN keputusan(spec_prior)` | 1.728 · **93,40%** | **95** | 2 |
| **R11** | L2 | `IF status_kesehatan(layak) AND kondisi_asuh(darurat) AND social(problematic) THEN keputusan(spec_prior)` | 576 · **93,40%** | **93** | 3 |
| **R12** | L2 | `IF status_kesehatan(layak) AND kondisi_asuh(memadai) AND kondisi_sosial(stabil) AND kondisi_ekonomi(tertekan) THEN keputusan(priority)` | 960 · **85,83%** | **86** | 4 |
| **R13** | L2 | `IF status_kesehatan(prioritas_medis) AND kondisi_asuh(memadai) THEN keputusan(priority)` | 1.728 · **78,13%** | **80** | 2 |
| **R14** | L2 | `IF status_kesehatan(layak) AND social(problematic) THEN keputusan(priority)` | *Condition dropping* dari cabang **78,13%** (raw match 1.440) | **78** | 2 |
| **R15** | L2 | `IF status_kesehatan(layak) AND kondisi_asuh(memadai) AND kondisi_sosial(stabil) AND kondisi_ekonomi(stabil) THEN keputusan(recommend)` | 192 · **66,67%** (**100%** jika `parents != great_pret`) | **70** | 4 |

### Profil Empiris Target KB `R1`–`R15` (Pada 12.960 Instansi UCI Nursery)
- **Cakupan Aturan (*Rule Coverage*):** 10.368 / 12.960 (**80,00%**)
- **Distribusi Keputusan (Salience berbasis Purity DT + Specificity):** `not_recom` = 4.320 (33,33%), `priority` = 3.552 (27,41%), `spec_prior` = 2.304 (17,78%), `recommend` = 192 (1,48%), `undecided` = 2.592 (20,00%)
- **Kasus Konflik Terdeteksi:** 576 instansi (4,44%) akibat generalisasi *condition dropping* `R14` berkonflik dengan aturan spesifik `R11` (`spec_prior`).
- **Kesesuaian Deskriptif terhadap Label 4-Kelas Dataset (pada 10.368 data tercakup):** 9.354 / 10.368 (**90,22%**) tanpa memakai atribut `parents`.

---

## 7. Rancangan Mesin Inferensi, Kasus Uji, & Eksperimen Pembanding

### Arsitektur Mesin Inferensi
1. **Akuisisi Offline (DT-Guided):** Induksi **ID3 Decision Tree** (*Root Entropy* 1,7151) + transformasi **Quinlan (1987)** (*Pruning $\tau=70\%$*, *Sub-tree Refactoring*, *Condition Dropping*).
2. **Forward Chaining Utama (Mandiri):** *Agenda-Driven Indexed Forward Chaining* (Dowling–Gallier + Alpha Fact Index, kompleksitas linear $O(N+K)$), dibandingkan dengan baseline *Naive Iterative Scan FC* ($O(R^2 \cdot P)$).
3. **Resolusi Konflik Hierarkis:** `Refractoriness` → `Salience (berbasis Purity DT)` → `Specificity` → `Recency (LEX)` → `Rule Order`. Dibandingkan dengan baseline `Rule Ordering (First-Match)` dan `Specificity-Only`.
4. **Pengayaan Opsional:** *Memoized Goal-Driven Backward Chaining* dengan *cycle detection* (`active_goals`) & *short-circuit evaluation*.
5. **Dual-Mode Explanation:** `HOW Trace` (iterasi, conflict set, aturan terpicu, fakta baru, konflik) + `WHY-NOT Diagnostics` (laporan premis kurang pada aturan terdekat saat `undecided`).

### 7 Kasus Uji Wajib (`TC-01` s.d. `TC-07`)
| Kode | Skenario | Output Harapan | Fokus Validasi |
| :---: | :--- | :---: | :--- |
| **TC-01** | Normal — Rekomendasi Reguler | `recommend` | Rantai `R3, R5, R6, R7 -> R15` |
| **TC-02** | Prioritas via Ekonomi Tertekan | `priority` | Rantai `R3, R5, R6, R8 -> R12` |
| **TC-03** | Darurat Asuh & Medis | `spec_prior` | Rantai `R2, R4, R6, R7 -> R10` |
| **TC-04** | Veto Kelayakan Kesehatan | `not_recom` | Veto `R9` (Salience 100) mengalahkan faktor darurat lain |
| **TC-05** | **Konflik Aturan** (`R11` vs `R14`) | `spec_prior` | Deteksi konflik *condition dropping* & keunggulan *Salience Purity + Specificity* atas *Rule Ordering* |
| **TC-06** | **Aturan Tidak Terpenuhi / Terpangkas ($\tau=70\%$)** | `undecided` | `has_nurs(improper)` gagal memicu `R4`/`R5` + uji *WHY-NOT Diagnostics* |
| **TC-07** | **Fakta Input Tidak Lengkap** | `undecided` | Tanpa `health` & `has_nurs`, hanya `R8` jalan, L2 tidak terpicu |

### 4 Eksperimen Pembanding
1. **Eksperimen 1 (Efisiensi Engine):** *Naive Iterative FC* vs *Agenda-Driven Indexed FC* pada 12.960 instansi (evaluasi premis, iterasi, waktu eksekusi, kesamaan output 100%).
2. **Eksperimen 2 (Resolusi Konflik & Order-Invariance):** *Rule Ordering* vs *Specificity-Only* vs *Hierarchical Salience (Purity DT) + Specificity + Recency* pada 576 kasus konflik + uji pengacakan urutan aturan.
3. **Eksperimen 3 (Validasi Akuisisi Decision Tree):** Perbandingan Tree A (8 atribut) vs Tree B (*fairness-aware* tanpa `parents`) serta sensitivitas ambang *pruning* $\tau \in \{60\%, 70\%, 80\%\}$.
4. **Eksperimen 4 (Pengayaan):** *Forward Chaining* vs *Memoized Backward Chaining* pada query tunggal (`keputusan(spec_prior)?`, `keputusan(not_recom)?`).

---

## 8. Status Progres Repositori Saat Ini

| Komponen | Lokasi File | Status |
| :--- | :--- | :---: |
| Panduan Resmi PDF | `docs/Panduan_Proyek_Akhir_KOM1327.pdf` | Selesai |
| Dataset & Dokumentasi Data | `data/nursery.data`, `data/README_data.md` | Selesai |
| Modul Persiapan Data & Unit Test | `src/data_prep.py`, `tests/test_data_prep.py` | Selesai |
| Modul Decision Tree ID3 & KB (`R1`–`R15`) | `src/dt_rule_extraction.py`, `src/knowledge_base.py`, `tests/test_dt_and_kb.py` | Selesai |
| Modul Mesin Inferensi Mandiri & Unit Test | `src/inference_engine.py`, `tests/test_inference_engine.py` | Selesai (Anggota C) |
| Daftar Dependensi | `requirements.txt` | Selesai |
| Rancangan & Kajian Metode | `docs/progress_report_problem_dan_metode.md` | Selesai |
| Diagram Arsitektur | `docs/diagram_arsitektur_simple.svg` | Selesai |
| Project Knowledge Base | `docs/PROJECT_KNOWLEDGE_BASE.md` | Selesai |
| Notebook Implementasi Python | `notebooks/topik3_sistem_pakar.ipynb` | **Selesai End-to-End (Tahap 0–5: Data Prep, ID3, KB R1–R15, Mesin Inferensi, Eksperimen 1–4, & Visualisasi)** |
| Proposal Ringkas (1–2 hal.) | `docs/proposal_ringkas.pdf` | **Belum** |
| Laporan Akhir (6–10 hal.) | `docs/laporan_proyek.pdf` | **Belum** |
| Slide Presentasi (8–12 slide) | `docs/presentasi.pptx` / `.pdf` | **Belum** |
| Log Kontribusi & Pengungkapan AI | `docs/log_kontribusi.md` | **Belum** |
