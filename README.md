# Proyek Akhir Kecerdasan Buatan (KOM1327) — Topik 3
## Sistem Pakar Berbasis Aturan dan Inferensi Logis

> **Program Studi Ilmu Komputer — IPB University**  
> **Tahun Akademik:** 2026/2027  
> **Periode Pengerjaan:** 26 November – 12 Desember 2026 (17 hari kalender)  
> **Batas Akhir Pengumpulan:** Sabtu, 12 Desember 2026, pukul 23.59 WIB  
> **Format:** Kelompok (4 mahasiswa)  
> **CLO Terkait:** CLO3 (Representasi Pengetahuan dan Inferensi) & CLO6 (Integrasi Proyek AI)

---

## 1. Deskripsi Proyek

Proyek ini membangun prototipe **Sistem Pakar Berbasis Aturan (*Rule-Based Expert System*)** menggunakan mekanisme **inferensi logis (*Forward Chaining*)** yang diimplementasikan secara mandiri dalam Python (Jupyter Notebook / Google Colab).

### Tujuan Proyek
Mahasiswa mampu:
1. Mengubah pengetahuan domain sederhana menjadi representasi **fakta** dan **aturan (IF–THEN)** dalam notasi proposisional/predikat sederhana.
2. Menerapkan mesin inferensi berbasis logika (**Forward Chaining** wajib secara mandiri; **Backward Chaining** sebagai pengayaan opsional).
3. Menelusuri dan menjelaskan alasan suatu kesimpulan diperoleh (*inference trace* / *explainability*).
4. Mengevaluasi kebenaran inferensi, cakupan aturan, konsistensi keputusan, serta menganalisis keterbatasan dan aspek etika sistem.

### Sumber Data & Batasan Penting
- **Dataset:** [UCI Nursery Dataset](https://archive.ics.uci.edu/dataset/76/nursery)
- **Atribut Dataset (8 fitur kategorikal):**
  - `parents`: kondisi pekerjaan/sosial orang tua (`usual`, `pretentious`, `great_pret`)
  - `has_nurs`: ketersediaan/kelayakan pengasuhan (`proper`, `less_proper`, `improper`, `critical`, `very_crit`)
  - `form`: bentuk struktur keluarga (`complete`, `completed`, `incomplete`, `foster`)
  - `children`: jumlah anak (`1`, `2`, `3`, `more`)
  - `housing`: kondisi tempat tinggal (`convenient`, `less_conv`, `critical`)
  - `finance`: kondisi finansial (`convenient`, `inconv`)
  - `social`: kondisi sosial (`nonprob`, `slightly_prob`, `problematic`)
  - `health`: kondisi kesehatan (`recommended`, `priority`, `not_recom`)
- **Batasan & Konteks Etika:**
  - Dataset hanya digunakan untuk tujuan akademik (sumber, tautan, langkah pengolahan, dan ketentuan pemanfaatan wajib dicantumkan).
  - Aturan yang disusun merupakan **prototipe akademik** buatan mahasiswa untuk skenario pendidikan yang disederhanakan, **bukan** aturan kebijakan resmi maupun aturan asli dari dataset.
  - Perbandingan hasil sistem dengan label asli dataset diperbolehkan sebagai bahan analisis, tetapi **tidak boleh** diklaim sebagai validasi aturan kebijakan asli.
  - Sistem ini **tidak boleh** dijadikan dasar keputusan seleksi/prioritas pendidikan di dunia nyata karena mengandung penyederhanaan aturan dan potensi bias normatif dari perancang aturan.

---

## 2. Rancangan Proyek

### 2.1 Formulasi Masalah (Input–Output)
- **Input:** Sekumpulan fakta awal (*initial facts*) mengenai seorang kandidat/pendaftar berdasarkan atribut UCI Nursery dalam notasi proposisional/predikat sederhana, misalnya:
  ```text
  health(priority), has_nurs(critical), finance(inconv), social(problematic), ...
  ```
- **Proses:** Mesin inferensi *Forward Chaining* mencocokkan fakta pada *Working Memory* dengan premis aturan di *Knowledge Base* secara iteratif (termasuk menurunkan fakta antara/*intermediate facts*) hingga mencapai kesimpulan akhir atau tidak ada lagi aturan yang dapat dipicu.
- **Output:**
  1. **Klasifikasi rekomendasi/prioritas** (contoh skema yang disederhanakan: `not_recom`, `recommend`, `priority`, `spec_prior`, atau `undecided` jika tidak ada aturan yang cocok).
  2. **Inference Trace (Jejak Inferensi):** Urutan iterasi, aturan yang terpicu, fakta baru yang dihasilkan, serta peringatan apabila terjadi konflik aturan atau fakta tidak mencukupi.
  3. **Penjelasan Keputusan:** Ringkasan naratif mengapa kesimpulan tersebut diperoleh.

### 2.2 Arsitektur Sistem Pakar (Akuisisi Aturan via Decision Tree + Inferensi Mandiri)

```text
[TAHAP OFFLINE: AKUISISI ATURAN (Quinlan, 1987)]
  UCI Nursery (12.960) ---> ID3 Decision Tree (Tanpa 'parents')
                                  |
         (Confidence Pruning tau=70%, Sub-tree Refactoring, Condition Dropping)
                                  v
+-------------------+       +---------------------------+
|   Input Kasus     | ----> | Working Memory & Index    |
| (Fakta Atribut)   |       | (Fakta Awal + Fakta Baru) |
+-------------------+       +-------------+-------------+
                                          |
                                          v
+-------------------+       +---------------------------+
|  Knowledge Base   | <---> |     Inference Engine      |
| (15 Aturan R1-R15 |       | - Indexed Forward Chaining|
|  Berbasis DT+Pur.)|       | - Conflict Resolution     |
+-------------------+       | - Backward Chaining (Opt.)|
                            +-------------+-------------+
                                          |
                                          v
                            +---------------------------+
                            |  Explanation & Tracer     |
                            | - Keputusan / undecided   |
                            | - HOW & WHY-NOT Trace     |
                            +---------------------------+
```

### 2.3 Rancangan Knowledge Base (15 Aturan Berbasis Decision Tree ID3 & Quinlan 1987)
Untuk menjawab sumber dan validitas aturan secara objektif, himpunan aturan tidak disusun berdasarkan intuisi semata, melainkan diekstrak dari **Decision Tree (ID3 berbasis Entropy & Information Gain)** pada atribut objektif (mengecualikan `parents` untuk mitigasi bias sosial), kemudian direfaktorisasi menjadi dua tingkat agar tetap menjalankan *multi-step chaining*:
1. **Aturan Tingkat 1 (8 Aturan Fakta Antara `R1`–`R8`):**
   - Dibentuk dari *root/level-1/level-2 split* teratas (`health` IG=0,9588; `has_nurs` IG=0,2944; `social` IG=0,0333; `housing` & `finance`) serta penggabungan pasangan nilai yang terbukti 100% ekuivalen (`proper == less_proper`, `nonprob == slightly_prob`).
   - Contoh:
     - `R1: IF health(not_recom) THEN status_kesehatan(ditolak)`
     - `R4: IF (has_nurs(critical) OR has_nurs(very_crit)) THEN kondisi_asuh(darurat)`
     - `R6: IF (social(nonprob) OR social(slightly_prob)) THEN kondisi_sosial(stabil)`
     - `R8: IF (housing(less_conv) OR housing(critical) OR finance(inconv)) THEN kondisi_ekonomi(tertekan)`
2. **Aturan Tingkat 2 (7 Aturan Keputusan Akhir `R9`–`R15`):**
   - Cabang daun pohon ber-purity $< 70\%$ dipangkas menjadi zona `undecided` (*confidence-threshold pruning* $\tau=70\%$, menyisakan 20,00% kasus `undecided`), sedangkan bobot *Salience* ditetapkan berdasarkan *Purity* Decision Tree:
     - `R9: IF status_kesehatan(ditolak) THEN keputusan(not_recom)` (Purity 100%, Salience 100)
     - `R10: IF status_kesehatan(prioritas_medis) AND kondisi_asuh(darurat) THEN keputusan(spec_prior)` (Purity 93,40%, Salience 95)
     - `R11: IF status_kesehatan(layak) AND kondisi_asuh(darurat) AND social(problematic) THEN keputusan(spec_prior)` (Purity 93,40%, Salience 93)
     - `R12: IF status_kesehatan(layak) AND kondisi_asuh(memadai) AND kondisi_sosial(stabil) AND kondisi_ekonomi(tertekan) THEN keputusan(priority)` (Purity 85,83%, Salience 86)
     - `R13: IF status_kesehatan(prioritas_medis) AND kondisi_asuh(memadai) THEN keputusan(priority)` (Purity 78,13%, Salience 80)
     - `R14: IF status_kesehatan(layak) AND social(problematic) THEN keputusan(priority)` (Hasil *condition dropping* Quinlan 1987, Salience 78)
     - `R15: IF status_kesehatan(layak) AND kondisi_asuh(memadai) AND kondisi_sosial(stabil) AND kondisi_ekonomi(stabil) THEN keputusan(recommend)` (Salience 70)

> **Catatan:** Total tepat **15 aturan** (`R1`–`R15`, cakupan **80,00%** / 10.368 dari 12.960 data, konflik **4,44%** / 576 data akibat *condition dropping* `R14`, `undecided` **20,00%** / 2.592 data) dan ditampilkan lengkap di notebook maupun laporan.

### 2.4 Rancangan Mesin Inferensi & Resolusi Konflik
- **Forward Chaining (Implementasi Mandiri):**
  - Menggunakan **Agenda-Driven Indexed Forward Chaining** (*Inverted Fact Index* + penghitung premis, kompleksitas linear $O(N+K)$) yang dibandingkan dengan *Naive Iterative Scan FC* sebagai baseline.
  - Menyimpan log setiap siklus (*HOW Trace*): nomor iterasi, kandidat aturan yang cocok (*conflict set*), aturan yang dipilih, fakta baru yang ditambahkan, serta *WHY-NOT Diagnostics* saat `undecided`.
- **Strategi Resolusi Konflik (untuk Eksperimen Pembanding):**
  - Bandingkan minimal dua strategi saat aturan `R11` (`spec_prior`) dan `R14` (`priority`) terpicu bersamaan (576 kasus konflik):
    1. **Rule Ordering (First-Match / Urutan Aturan):** Aturan yang ditulis lebih awal diprioritaskan.
    2. **Hierarchical Salience (berbasis Purity DT) + Specificity + Recency:** Aturan dengan *Purity/Salience* dan jumlah syarat lebih spesifik diprioritaskan secara *order-invariant*.
- **Backward Chaining (Pengayaan Opsional):**
  - *Memoized Goal-Driven Backward Chaining* untuk memverifikasi hipotesis tertentu (misal: *"Apakah kandidat ini masuk kategori `spec_prior`?"*).

### 2.5 Rancangan Eksperimen & Kasus Uji (*Test Cases*)
Wajib menyertakan **minimal 5 kasus uji** (dirancang **7 kasus uji `TC-01`–`TC-07`**) dengan *trace* inferensi lengkap, mencakup:
1. **`TC-01` — Normal / Rekomendasi Standar (`recommend`):** `R3, R5, R6, R7` $\rightarrow$ `R15`.
2. **`TC-02` — Prioritas Ekonomi Tertekan (`priority`):** `R3, R5, R6, R8` $\rightarrow$ `R12`.
3. **`TC-03` — Prioritas Khusus (`spec_prior`):** `R2, R4, R6, R7` $\rightarrow$ `R10`.
4. **`TC-04` — Penolakan Kritis (`not_recom`):** `health = not_recom` (`R1` $\rightarrow$ `R9`, Salience 100) mengalahkan faktor darurat lain.
5. **`TC-05` — Konflik Aturan (`R11` vs `R14`):** `health=recommended`, `has_nurs=critical`, `social=problematic` memicu `R11 -> spec_prior` (Sal 93, Spec 3) sekaligus `R14 -> priority` (Sal 78, Spec 2), menguji resolusi konflik.
6. **`TC-06` — Aturan Tidak Terpenuhi / Cabang Terpangkas (`undecided`):** `has_nurs=improper` membuat `R4`/`R5` tidak terpenuhi (cabang ber-purity $<70\%$), memicu `undecided` + *WHY-NOT Diagnostics*.
7. **`TC-07` — Fakta Input Tidak Lengkap (`undecided`):** Tanpa fakta `health` & `has_nurs`, hanya `R8` yang terpicu dan sistem melaporkan syarat yang kurang.

**Eksperimen Tambahan / Pembanding:**
- Bandingkan efisiensi *Naive Iterative FC* vs *Agenda-Driven Indexed FC* pada 12.960 data.
- Bandingkan strategi resolusi konflik (*Rule Ordering* vs *Hierarchical Salience berbasis Purity + Specificity*) pada 576 kasus konflik + uji pengacakan urutan aturan.
- Analisis validitas ekstraksi Decision Tree (Tree A 8-atribut vs Tree B *fairness-aware* 7-atribut, serta variasi ambang pemangkasan $\tau$).
- (Pengayaan) Bandingkan *Forward Chaining* vs *Memoized Backward Chaining* pada query tunggal.

### 2.6 Metrik Evaluasi & Analisis
- **Kebenaran Inferensi:** Kesesuaian output sistem terhadap *expected output* pada seluruh *test cases* yang dirancang.
- **Cakupan Aturan (*Rule Coverage*):** Persentase sampel data UCI Nursery yang berhasil menghasilkan keputusan vs. yang tidak tercakup (`undecided`).
- **Konsistensi Keputusan:** Jumlah kasus yang memicu konflik aturan dan bagaimana strategi resolusi menanganinya secara konsisten.
- **Kemampuan Penjelasan (*Traceability*):** Kejelasan *trace* langkah demi langkah dari fakta awal hingga kesimpulan.
- **Analisis Kesalahan & Keterbatasan:** Pembahasan kelemahan sistem berbasis aturan (kaku terhadap kombinasi baru, konflik antaraturan, *knowledge acquisition bottleneck*, tidak menangani ketidakpastian probabilistik).

---

## 3. Hal-Hal yang Harus Dilakukan (Checklist & Jadwal)

### Pekan Aktivitas 1: Desain (26–30 November 2026)
- [ ] Konfirmasi pembagian peran 4 anggota kelompok.
- [ ] Unduh dan eksplorasi dataset **UCI Nursery** (distribusi nilai tiap atribut dan label).
- [ ] Tetapkan skema klasifikasi rekomendasi/prioritas yang disederhanakan dan tulis konteks etikanya.
- [ ] Rancang **10–15 aturan IF–THEN** beserta notasi proposisional/predikat (termasuk fakta antara).
- [ ] Rancang minimal 5 *test cases* (termasuk kasus konflik, tidak terpenuhi, dan tidak ada keputusan) serta skenario eksperimen pembanding.
- [ ] **Output Wajib:** Susun **Proposal Ringkas (1–2 halaman)**.

### Pekan Aktivitas 2: Implementasi (1–6 Desember 2026)
- [ ] Buat skrip/cell pemuatan data UCI Nursery dan konversi baris data menjadi representasi fakta.
- [ ] Implementasikan struktur data **Knowledge Base** dan **Working Memory** di Python.
- [ ] Implementasikan algoritme **Forward Chaining secara mandiri** (tanpa library expert system siap pakai).
- [ ] Implementasikan fitur **Inference Tracer** (mencatat iterasi, aturan terpicu, fakta baru, konflik, dan status *undecided*).
- [ ] Jalankan pengujian fungsional awal dan catat hasil *baseline* pada *test cases*.
- [ ] *(Opsional)* Implementasikan **Backward Chaining** sebagai pengayaan.
- [ ] **Output Wajib:** Notebook implementasi awal, hasil pengujian fungsional, hasil baseline, dan bukti eksperimen pertama.

### Pekan Aktivitas 3: Evaluasi & Finalisasi (7–12 Desember 2026)
- [ ] Jalankan eksperimen final: *trace* lengkap ≥ 5 kasus uji, uji konflik/unmatched/undecided, uji resolusi konflik, dan evaluasi cakupan pada data UCI Nursery.
- [ ] Buat visualisasi/tabel ringkasan hasil (tabel *knowledge base*, tabel *test cases* & hasil, diagram alur inferensi, grafik cakupan aturan & distribusi keputusan).
- [ ] Lakukan analisis kesalahan, keterbatasan metode, serta refleksi etika.
- [ ] Pastikan Notebook Python dapat dijalankan ulang dari awal sampai akhir (*Restart & Run All*) dengan instruksi library, `random seed`, lokasi data, dan penjelasan keluaran.
- [ ] Tulis **Laporan Proyek (6–10 halaman di luar lampiran)**.
- [ ] Susun **Slide Presentasi (8–12 slide)** dan siapkan demo singkat (input → proses inferensi → output & trace → evaluasi).
- [ ] Lengkapi **Log Kontribusi** tiap anggota + pernyataan pengungkapan penggunaan AI generatif.
- [ ] Review bersama seluruh anggota (semua anggota harus memahami kode, perhitungan/inferensi, dan hasil).
- [ ] **Output Wajib:** Kumpulkan folder/tautan repositori sebelum **Sabtu, 12 Desember 2026, pukul 23.59 WIB**.

---

## 4. Pembagian Peran Kelompok

> Pembagian berikut adalah **peran utama**, bukan pemisahan tanggung jawab mutlak. Seluruh anggota wajib terlibat dalam peninjauan kode, laporan, dan presentasi serta mampu menjelaskan keseluruhan solusi secara individual.

| **Peran** | **Anggota** | **NIM** | **Fokus Tanggung Jawab** |
| :--- | :--- | :--- | :--- |
| **Anggota A** | Azalia Noverizqy Aqila Pramono | M0403241123 | Formulasi masalah, penyusunan skema klasifikasi & konteks etika, tinjauan metode, perancangan aturan & eksperimen. |
| **Anggota B** | Nadya Shafwah Rizalti | M0403241007 | Pengumpulan/persiapan data UCI Nursery, audit atribut, konversi data ke representasi fakta input, dokumentasi sumber data. |
| **Anggota C** | Rafael Federico Atantya | M0403241108 | Implementasi mandiri Forward Chaining (+ opsional Backward Chaining), mekanisme resolusi konflik, pengujian fungsional, dan reproduksibilitas notebook. |
| **Anggota D** | Ferdy Alfalah | M0403241097 | Evaluasi (kebenaran inferensi, cakupan aturan, konsistensi), visualisasi *trace* & hasil, analisis kesalahan/keterbatasan, serta integrasi laporan & slide. |

---

## 5. Persyaratan Pengumpulan Akhir & Struktur Folder

Kumpulkan satu folder atau tautan repositori yang dapat diakses dosen dengan struktur yang disarankan sebagai berikut:

```text
proyek-ai-topik3/
├── README.md                          # Deskripsi, rancangan, dan panduan menjalankan proyek
├── data/
│   ├── nursery.data                   # Dataset UCI Nursery (atau skrip unduh otomatis)
│   └── README_data.md                 # Sumber, tautan, deskripsi atribut, & langkah persiapan
├── notebooks/
│   └── topik3_sistem_pakar.ipynb      # Notebook utama (dapat dijalankan ulang end-to-end)
├── docs/
│   ├── proposal_ringkas.pdf           # Proposal ringkas Pekan 1 (1-2 halaman)
│   ├── laporan_proyek.pdf             # Laporan akhir (6-10 halaman, di luar lampiran)
│   ├── presentasi.pdf / .pptx         # Slide presentasi (8-12 slide)
│   └── log_kontribusi.md              # Log kontribusi anggota & pengungkapan AI generatif
└── requirements.txt                   # Daftar library Python yang digunakan
```

### Checklist 5 Komponen Wajib Pengumpulan
1. **Laporan Proyek (6–10 halaman di luar lampiran):** Latar belakang & tujuan, problem formulation, data & preprocessing, metode & justifikasi, rancangan eksperimen, hasil, analisis kesalahan & keterbatasan, etika, kesimpulan, referensi.
2. **Notebook Python:** Dapat dieksekusi ulang dari awal sampai akhir, dilengkapi instruksi library, `random seed`, lokasi data, dan penjelasan keluaran.
3. **Data / Instansi Input:** File data atau skrip persiapan & petunjuk pengambilan data beserta tautan sumber agar dapat direproduksi.
4. **Slide Presentasi (8–12 slide) & Demo Singkat:** Memperlihatkan input, proses inti algoritme, output (*trace*), dan evaluasi.
5. **Log Kontribusi:** Rincian tugas dan bukti pekerjaan tiap anggota + pengungkapan penggunaan AI generatif jika relevan.

---

## 6. Rubrik Penilaian Proyek

Bobot proyek PBL adalah **40%** dari total nilai mata kuliah KOM1327. Distribusi penilaian di dalam proyek:

| Aspek | Bobot | Indikator Utama |
| :--- | :---: | :--- |
| **Formulasi masalah** | 20% | Tujuan, ruang lingkup, input–output, batasan, dan relevansi pendekatan AI jelas. |
| **Pemilihan metode dan implementasi** | 25% | Justifikasi metode; pipeline Python benar, terstruktur, dapat dijalankan, dan terdokumentasi. |
| **Evaluasi dan analisis** | 25% | Pengujian sesuai metode, pembandingan valid, interpretasi hasil, dan keterbatasan. |
| **Komunikasi** | 15% | Laporan/presentasi sistematis, visualisasi/demo relevan, argumentasi berbasis bukti. |
| **Kolaborasi dan etika** | 15% | Kontribusi seimbang, pemahaman anggota, sitasi, dan penggunaan AI bertanggung jawab. |
| **Total** | **100%** | |

---

## 7. Referensi Awal
- Panduan Proyek Akhir Mata Kuliah Kecerdasan Buatan (KOM1327), Program Studi Ilmu Komputer, IPB University, 2026/2027.
- Bohanec, M., & Zupan, B. (1997). *Nursery* [Dataset]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/76/nursery
- Quinlan, J. R. (1987). Generating production rules from decision trees. *IJCAI-87*, 304–307.
- Russell, S., & Norvig, P. *Artificial Intelligence: A Modern Approach* (Bab Logical Agents / Knowledge Representation & Inference).
