# Slide Presentasi Final — Proyek Akhir KOM1327 (Topik 3)
## Sistem Pakar Berbasis Aturan dan Inferensi Logis (Kelompok 17)

> **Panduan:** Disarankan **8–12 slide** + demo singkat (input, proses inti algoritme, output, evaluasi). Di bawah ini tersusun **11 slide** siap pindah ke Canva / PowerPoint / Google Slides.

---

## Slide 1 — Judul & Anggota Kelompok
- **Judul:** Sistem Pakar Berbasis Aturan dan Inferensi Logis untuk Rekomendasi Prioritas Penerimaan Pendidikan Anak Usia Dini
- **Subjudul:** Proyek Akhir Kecerdasan Buatan (KOM1327) — Topik 3 · Kelompok 17 (IPB University, 2026/2027)
- **Anggota:**
  - Azalia Noverizqy Aqila Pramono (`M0403241123`) — Anggota A
  - Nadya Shafwah Rizalti (`M0403241007`) — Anggota B
  - Rafael Federico Atantya (`M0403241108`) — Anggota C
  - Ferdy Alfalah (`M0403241097`) — Anggota D

---

## Slide 2 — Latar Belakang & Rumusan Masalah
- **Konteks Domain:** Keterbatasan kuota penerimaan siswa pendidikan usia dini menuntut sistem pendukung keputusan yang **konsisten, transparan, dan dapat dijelaskan** (*explainable*).
- **Rumusan Masalah:** Bagaimana menghasilkan rekomendasi prioritas penerimaan dari ribuan kombinasi atribut pendaftar menggunakan **10–15 aturan logika IF–THEN** dan inferensi mandiri yang mampu menangani konflik serta kasus abu-abu?
- **3 Tantangan Utama:**
  1. 12.960 kombinasi data vs batas 10–15 aturan.
  2. Potensi konflik antaraturan rekomendasi.
  3. Penanganan jujur kasus di luar cakupan (`undecided`).

---

## Slide 3 — Dataset UCI Nursery & Audit Data
- **Sumber:** UCI Nursery Dataset (Bohanec & Zupan, 1997; CC BY 4.0) — **hanya untuk tujuan akademik**.
- **Statistik Audit (`src/data_prep.py`):**
  - **12.960 instansi**, **8 atribut kategorikal**, **0 *missing values***, **0 duplikat** (ruang Kartesian penuh).
  - Pembersihan baris kosong akhir & normalisasi `non-prob` → `nonprob`.
  - Veto mutlak `health=not_recom` (100% dari 4.320 data).
  - Ketimpangan kelas ekstrem: `recommend` asli hanya **2 instansi (0,015%)** → disederhanakan menjadi **4 kelas** (`not_recom`, `spec_prior`, `priority`, `recommend`) + status **`undecided`**.
- **Visual:** `docs/figures/fig_1.png` (Distribusi 5 kelas vs 4 kelas).

---

## Slide 4 — Akuisisi Aturan Berbasis Decision Tree ID3 (Fairness-Aware)
- **Mengapa ID3?** Menghindari aturan subjektif; menggunakan *Entropy* & *Information Gain* (Root Entropy = 1,7151 bit).
- **Tree A (8 atribut) vs Tree B (7 atribut tanpa `parents`):**
  - Tree A: 24 dari 32 daun memakai `parents` (berisiko bias sosial-pekerjaan).
  - Tree B (*Fairness-Aware*): **0 daun memakai `parents`**, fokus pada kesehatan, pengasuhan, sosial, hunian, dan finansial.
- **Transformasi Quinlan (1987):** *Confidence-Threshold Pruning* ($\tau=70\%$) memangkas 12 daun ambigu → `undecided`, *Sub-tree Refactoring* → 8 aturan fakta antara, *Condition Dropping* pada `R14`.
- **Visual:** `docs/figures/fig_2.png` (Information Gain Level 0 vs Sub-tree).

---

## Slide 5 — Arsitektur & Knowledge Base 15 Aturan (`R1`–`R15`)
- **Hierarchical Knowledge Base (2 Lapisan):**
  - **Lapisan 1 (`R1`–`R8`):** 8 aturan penurun fakta antara (`status_kesehatan`, `kondisi_asuh`, `kondisi_sosial`, `kondisi_ekonomi`).
  - **Lapisan 2 (`R9`–`R15`):** 7 aturan keputusan akhir dengan bobot *Salience* berbasis *Purity* Decision Tree (`R9=100` veto kesehatan s.d. `R15=70`).
- **Visual:** `docs/diagram_arsitektur_simple.svg` (Diagram alur 4 blok: Input → Hierarchical KB → Inference & Conflict Engine → Output & Explanation).

---

## Slide 6 — Mesin Inferensi Mandiri & Resolusi Konflik
- **Agenda-Driven Indexed Forward Chaining ($O(N+K)$):**
  - Menggunakan *Inverted Fact-to-Rule Index*, `unsatisfied_count`, dan antrean agenda — tanpa library *expert system* siap pakai.
- **Hierarchical Conflict Resolution:**
  - Urutan: **Refractoriness → Salience → Specificity → Recency → Rule Order**.
- **Pengayaan:** **Memoized Backward Chaining** (*goal-driven*, *cache*, *cycle guard*).
- **Dual-Mode Explanation:** **HOW Trace** (jejak aturan & konflik) + **WHY-NOT Diagnostics** (premis kurang saat `undecided`).

---

## Slide 7 — Demo Singkat & 7 Kasus Uji (`TC-01`–`TC-07`)
- **Alur Demo Live (`notebooks/topik3_sistem_pakar.ipynb`):**
  - **Input:** Fakta predikat dari `TC-01` s.d. `TC-07`.
  - **Proses:** *Indexed Forward Chaining* + *Conflict Resolver*.
  - **Output:** Keputusan + *HOW Trace* + *WHY-NOT*.
- **Sorotan Kasus Kritis:**
  - `TC-04` (Veto): `R1 → R9` (`not_recom`, Salience 100).
  - `TC-05` (Konflik `R11` vs `R14`): `R11` (`spec_prior`, Sal=93, Spec=3) mengalahkan `R14` (`priority`, Sal=78, Spec=2).
  - `TC-06` & `TC-07` (`undecided`): *WHY-NOT* melaporkan premis kurang secara eksplisit.
- **Verifikasi:** **36 unit test (`pytest -v`) lulus 100%**.

---

## Slide 8 — Hasil Eksperimen 1 & 4: Efisiensi Mesin Inferensi
- **Eksperimen 1 (Naive FC vs Indexed FC pada 12.960 Data):**
  - Kesamaan keputusan: **100,00%** (12.960 / 12.960).
  - Evaluasi premis turun dari **1.006.704 → 152.928** (**reduksi 84,81%**).
  - Waktu eksekusi: **1.062,88 ms → 788,64 ms** (**1,35× lebih cepat**).
- **Eksperimen 4 (FC vs Memoized BC pada 500 Sampel):**
  - Kesamaan **100%**; query `keputusan(spec_prior)` **4,84× lebih cepat** (5,44 ms vs 26,33 ms), `keputusan(not_recom)` **7,64× lebih cepat** (3,45 ms vs 26,37 ms).
- **Visual:** `docs/figures/fig_3.png`.

---

## Slide 9 — Hasil Eksperimen 2: Resolusi Konflik & Order-Invariance
- **576 kasus konflik (4,44%)** antara `R11` (`spec_prior`) dan `R14` (`priority`).
- **Hasil Uji 5 Urutan KB (Normal, Dibalik, 3 Acak):**
  - `hierarchical`: **100% Order-Invariance** (0 kasus terdegradasi).
  - `specificity_only`: **100% Order-Invariance**.
  - `rule_ordering`: **0% Order-Invariance** saat dibalik/diacak — seluruh 576 kasus darurat terdegradasi menjadi `priority`.
- **Visual:** `docs/figures/fig_4.png`.

---

## Slide 10 — Cakupan Aturan, Keterbatasan, & Etika
- **Rule Coverage (12.960 Data):** **10.368 / 12.960 (80,00%)** tercakup; **2.592 (20,00%)** `undecided`.
- **Kesesuaian Deskriptif (Covered):** **90,22%** terhadap `label_4class` (*catatan: bukan validasi kebijakan resmi*).
- **Keterbatasan:** *Fairness–Accuracy Trade-off* (tanpa `parents`), *brittleness* pada `has_nurs=improper`, tanpa probabilitas.
- **Etika:** Prototipe akademik saja, *human-in-the-loop* via `undecided`, dan penggunaan AI generatif diungkapkan transparan.
- **Visual:** `docs/figures/fig_5.png`.

---

## Slide 11 — Kesimpulan & Penutup
- Sistem pakar berbasis 15 aturan hierarkis + *Agenda-Driven Indexed FC* + *Hierarchical Conflict Resolution* berhasil dibangun mandiri dan teruji end-to-end.
- **Pencapaian Kunci:** 100% kebenaran uji, **84,81%** reduksi evaluasi premis, **100%** *order-invariance* pada 576 konflik, **80,00%** *rule coverage*, serta penjelasan transparan (*HOW* & *WHY-NOT*).
- **Terima kasih!** — Repositori: `https://github.com/rafaelatantya/Project-AI-3`
