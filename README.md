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

### 2.2 Arsitektur Sistem Pakar

```text
+-------------------+       +---------------------------+
|   Input Kasus     | ----> |      Working Memory       |
| (Fakta Atribut)   |       | (Fakta Awal + Fakta Baru) |
+-------------------+       +-------------+-------------+
                                          |
                                          v
+-------------------+       +---------------------------+
|  Knowledge Base   | <---> |     Inference Engine      |
| (10-15 Aturan     |       | - Forward Chaining (Wajib)|
|  IF-THEN + Bobot) |       | - Conflict Resolution     |
+-------------------+       | - Backward Chaining (Opt.)|
                            +-------------+-------------+
                                          |
                                          v
                            +---------------------------+
                            |  Explanation & Tracer     |
                            | - Kesimpulan Akhir        |
                            | - Jejak Aturan (Trace)    |
                            | - Deteksi Konflik/Kosong  |
                            +---------------------------+
```

### 2.3 Rancangan Knowledge Base (10–15 Aturan)
Untuk memastikan inferensi benar-benar memanfaatkan *chaining* (bukan sekadar percabangan `if-else` satu lapis), aturan dibagi menjadi dua tingkat:
1. **Aturan Tingkat 1 (Penurunan Fakta Antara / *Intermediate Facts*):**
   - Mengelompokkan kondisi risiko keluarga, urgensi sosial-ekonomi, kelayakan pengasuhan, atau kelayakan kesehatan.
   - Contoh:
     - `R1: IF health(not_recom) THEN kelayakan_kesehatan(ditolak)`
     - `R2: IF housing(critical) AND finance(inconv) THEN tekanan_ekonomi(tinggi)`
     - `R3: IF has_nurs(critical) OR has_nurs(very_crit) THEN kebutuhan_asuh(mendesak)`
     - `R4: IF social(problematic) AND tekanan_ekonomi(tinggi) THEN kerentanan_sosial(tinggi)`
2. **Aturan Tingkat 2 (Penentuan Rekomendasi / Prioritas Akhir):**
   - Menggabungkan fakta antara dan/atau fakta input menjadi keputusan rekomendasi.
   - Contoh:
     - `R10: IF kelayakan_kesehatan(ditolak) THEN keputusan(not_recom)`
     - `R11: IF health(priority) AND kebutuhan_asuh(mendesak) THEN keputusan(spec_prior)`
     - `R12: IF health(recommended) AND kerentanan_sosial(tinggi) THEN keputusan(priority)`
     - `R13: IF health(recommended) AND social(nonprob) AND finance(convenient) THEN keputusan(recommend)`

> **Catatan:** Susun total **10–15 aturan** yang bersih, terstruktur, dan ditampilkan lengkap di notebook maupun laporan.

### 2.4 Rancangan Mesin Inferensi & Resolusi Konflik
- **Forward Chaining (Implementasi Mandiri):**
  - Melakukan iterasi selama masih ada aturan yang premisnya terpenuhi oleh *Working Memory* dan konklusinya belum pernah ditambahkan (atau aturan belum pernah dipicu).
  - Menyimpan log setiap siklus: nomor iterasi, kandidat aturan yang cocok (*conflict set*), aturan yang dipilih, dan fakta baru yang ditambahkan.
- **Strategi Resolusi Konflik (untuk Eksperimen Pembanding):**
  - Bandingkan minimal dua strategi ketika lebih dari satu aturan keputusan terpicu secara bersamaan, misalnya:
    1. **Rule Ordering (First-Match / Urutan Aturan):** Aturan yang ditulis lebih awal diprioritaskan.
    2. **Specificity / Priority-Based:** Aturan dengan jumlah premis lebih spesifik atau tingkat prioritas lebih tinggi (misal aturan penolakan kesehatan/keselamatan mengalahkan aturan prioritas biasa) diprioritaskan.
- **Backward Chaining (Pengayaan Opsional):**
  - Memverifikasi hipotesis tertentu (misal: *"Apakah kandidat ini masuk kategori `spec_prior`?"*) dengan menelusuri mundur dari goal ke fakta awal.

### 2.5 Rancangan Eksperimen & Kasus Uji (*Test Cases*)
Wajib menyertakan **minimal 5 kasus uji** dengan *trace* inferensi lengkap, mencakup:
1. **Kasus 1 — Normal / Rekomendasi Standar:** Menunjukkan rantai inferensi multi-langkah hingga `recommend`.
2. **Kasus 2 — Prioritas Tinggi / Khusus:** Menunjukkan kombinasi beberapa fakta antara menuju `priority` atau `spec_prior`.
3. **Kasus 3 — Penolakan Kritis:** Menunjukkan kondisi `health = not_recom` menghasilkan `not_recom`.
4. **Kasus 4 — Konflik Aturan (*Conflicting Rules*):** Kasus yang memicu dua aturan dengan kesimpulan berbeda (misal `health = not_recom` sekaligus `has_nurs = very_crit` & `finance = inconv`), untuk menguji bagaimana sistem mendeteksi dan menyelesaikan konflik.
5. **Kasus 5 — Aturan Tidak Terpenuhi / Tidak Ada Keputusan (*Unmatched / Undecided*):** Kasus dengan kombinasi atribut di luar cakupan aturan atau fakta tidak lengkap sehingga tidak ada keputusan akhir yang terpicu, dan sistem melaporkannya secara eksplisit.

**Eksperimen Tambahan / Pembanding:**
- Uji cakupan aturan (*rule coverage*) dan distribusi keputusan pada sampel/keseluruhan data UCI Nursery.
- Bandingkan hasil keputusan antar strategi resolusi konflik (misal *rule ordering* vs *priority/specificity*).
- (Opsional) Bandingkan efisiensi dan jejak *Forward Chaining* vs *Backward Chaining* pada kasus uji yang sama.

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
- Bohanec, M. (1997). *Nursery* [Dataset]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/76/nursery
- Russell, S., & Norvig, P. *Artificial Intelligence: A Modern Approach* (Bab Logical Agents / Knowledge Representation & Inference).
