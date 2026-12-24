# LAPORAN PROYEK AKHIR
## MATA KULIAH KECERDASAN BUATAN (KOM1327)

**Program Studi Ilmu Komputer — Sekolah Sains Data, Matematika, dan Informatika**  
**IPB University — Tahun Akademik 2026/2027**

### Sistem Pakar Berbasis Aturan dan Inferensi Logis untuk Rekomendasi Prioritas Penerimaan Pendidikan Anak Usia Dini
*Topik 3 — Hierarchical Rule-Based Expert System dengan Agenda-Driven Indexed Forward Chaining dan Akuisisi Aturan Decision Tree ID3*

**Disusun oleh Kelompok 17:**

| Peran | Nama Lengkap | NIM | Fokus Utama |
| :--- | :--- | :--- | :--- |
| Anggota A | Azalia Noverizqy Aqila Pramono | M0403241123 | Formulasi, Metode, & Eksperimen |
| Anggota B | Nadya Shafwah Rizalti | M0403241007 | Data Prep, Audit, & Fact Encoder |
| Anggota C | Rafael Federico Atantya | M0403241108 | Mesin Inferensi & Reproduksibilitas |
| Anggota D | Ferdy Alfalah | M0403241097 | Evaluasi, Visualisasi, & Dokumentasi |

- **Periode Pengerjaan:** 26 November – 12 Desember 2026
- **Repositori:** https://github.com/rafaelatantya/Project-AI-3

---

## Abstrak

Seleksi penerimaan siswa pada lembaga pendidikan anak usia dini dengan keterbatasan kuota menuntut sistem pendukung keputusan yang konsisten, transparan, dan dapat dijelaskan (*explainable*). Proyek ini merancang dan mengimplementasikan prototipe akademik **Sistem Pakar Berbasis Aturan** (*Hierarchical Rule-Based Expert System*) pada studi kasus **UCI Nursery Dataset** (12.960 instansi, 8 atribut kategorikal). Untuk mengatasi keterbatasan 10–15 aturan pada ruang keadaan ribuan kombinasi, kami menggabungkan akuisisi aturan berbasis **Decision Tree ID3** yang sadar keadilan (*fairness-aware*, tanpa atribut subjektif parents) dengan struktur **Knowledge Base 2 lapisan** berisi tepat 15 aturan (R1–R8 fakta antara dan R9–R15 keputusan akhir). Mesin inferensi **Agenda-Driven Indexed Forward Chaining** diimplementasikan secara mandiri dalam Python bersama resolusi konflik bertingkat (*Refractoriness → Salience → Specificity → Recency*), pengayaan **Memoized Backward Chaining**, serta fasilitas penjelasan **HOW Trace** dan **WHY-NOT Diagnostics**. Hasil evaluasi pada 12.960 data menunjukkan kesamaan keputusan 100% terhadap *Naive Forward Chaining* dengan reduksi evaluasi premis sebesar **84,81%** (*speedup* 1,35×), cakupan aturan **80,00%** (10.368 data), ketahanan resolusi konflik **100% order-invariant** pada 576 kasus konflik, serta kejujuran epistemik melalui status undecided pada 20,00% kasus abu-abu untuk peninjauan manusia.

---

## 1. Latar Belakang dan Tujuan

Lembaga pendidikan anak usia dini (*nursery school*) sering menghadapi kondisi kelebihan pendaftar (*excessive enrollment*) dibandingkan daya tampung yang tersedia. Dalam situasi keterbatasan kuota, penentuan prioritas penerimaan tidak cukup hanya menghasilkan peringkat, melainkan wajib bersifat konsisten, adil, dan mampu memberikan penjelasan objektif (*objective explanation*) kepada keluarga pendaftar [6].

Dalam perspektif Kecerdasan Buatan modern, seleksi pendidikan termasuk keputusan berdampak tinggi (*high-stakes decision-making*). Sebagaimana ditekankan oleh Rudin [8], domain berisiko tinggi menuntut model yang secara inheren dapat diinterpretasi (*inherently interpretable*), bukan sekadar model *black-box*. Oleh karena itu, pendekatan **Sistem Pakar Berbasis Aturan dan Inferensi Logis** (CLO3 & CLO6) sangat relevan karena setiap kesimpulan dapat ditelusuri langkah demi langkah.

**Tujuan proyek ini adalah:**
1. Merumuskan skema klasifikasi prioritas pendidikan yang disederhanakan beserta konteks etikanya pada studi kasus UCI Nursery.
2. Menyusun *Knowledge Base* berisi tepat 15 aturan IF–THEN hierarkis dalam notasi predikat sederhana yang diekstraksi secara sistematis melalui Decision Tree ID3.
3. Mengimplementasikan mesin inferensi *Forward Chaining* secara mandiri dalam Python beserta mekanisme resolusi konflik, pengayaan *Backward Chaining*, serta fasilitas penjelasan *HOW* dan *WHY-NOT*.
4. Mengevaluasi kebenaran inferensi, efisiensi komputasi, cakupan aturan, konsistensi resolusi konflik, serta keterbatasan sistem secara empiris.

---

## 2. Formulasi Masalah (*Problem Formulation*)

### 2.1 Representasi Input–Output
- **Input:** Himpunan fakta awal berbentuk predikat satu argumen atribut(nilai) yang diturunkan dari atribut pendaftar pada UCI Nursery, misalnya health(priority), has_nurs(critical), finance(inconv), dan social(problematic).
- **Proses:** Mesin inferensi mencocokkan fakta pada *Working Memory* dengan premis aturan di *Knowledge Base* secara iteratif (menurunkan fakta antara Lapisan 1 lalu keputusan Lapisan 2) hingga mencapai titik tetap (*fixpoint*).
- **Output:** (1) Keputusan prioritas akhir dari 4 kelas yang disederhanakan (not_recom, spec_prior, priority, recommend) atau status diagnostik undecided; (2) *HOW Trace* berisi urutan aturan terpicu dan log konflik; serta (3) *WHY-NOT Diagnostics* berupa premis yang kurang saat status undecided.

### 2.2 Penyederhanaan Kelas dan Tantangan Utama
Pada dataset asli UCI Nursery terdapat 5 label kelas, namun label recommend hanya berjumlah 2 instansi (0,015%) dan very_recom berjumlah 328 instansi (2,53%). Mempertahankan pemisahan keduanya dalam basis 10–15 aturan tidak efisien, sehingga keduanya digabungkan secara konseptual menjadi kelas recommend (total 330 instansi; 2,55%), menghasilkan 4 kelas utama ditambah 1 status eksplisit undecided.

Terdapat tiga tantangan utama yang diselesaikan: (1) ruang kombinasi mencapai 12.960 instansi sementara basis pengetahuan dibatasi 10–15 aturan; (2) potensi konflik ketika lebih dari satu aturan keputusan aktif bersamaan; serta (3) kebutuhan penanganan jujur untuk kasus abu-abu atau fakta input tidak lengkap tanpa memaksakan aturan *catch-all*.

---

## 3. Data dan Pra-pemrosesan (*Data & Preprocessing*)

Dataset yang digunakan adalah **UCI Nursery Dataset** (Bohanec & Zupan, 1997; DOI: 10.24432/C5P88W, lisensi CC BY 4.0) yang tersedia secara lokal pada berkas data/nursery.data beserta dokumentasinya [2].

Hasil audit empiris melalui modul src/data_prep.py dan 28 unit test pada tests/test_data_prep.py menunjukkan:
1. **Kelengkapan Ruang Kartesian:** Tepat **12.960 baris valid**, 8 atribut kategorikal, **0 *missing values***, dan **0 duplikat** (3 × 5 × 4 × 4 × 3 × 2 × 3 × 3 = 12.960).
2. **Pembersihan & Normalisasi:** Baris kosong terakhir pada nursery.data (baris ke-12.961) dibuang otomatis. Selain itu, nilai non-prob yang tercatat pada nursery.names dinormalisasi ke bentuk kanonik nonprob sesuai data aktual.
3. **Sifat Veto Kesehatan:** 100% dari 4.320 instansi dengan health=not_recom berlabel not_recom.
4. **Ekuivalensi Distribusi Bersyarat:** Uji berpasangan membuktikan bahwa distribusi label untuk has_nurs=proper identik 100% dengan less_proper, dan social=nonprob identik 100% dengan slightly_prob. Temuan ini menjadi dasar pengelompokan disjungtif pada aturan R5 dan R6.
5. **Fact Encoding:** Fungsi encode_dataframe_to_facts() mengonversi tiap baris menjadi himpunan predikat dengan include_parents=False secara default demi mitigasi bias sosial-pekerjaan.

![Gambar 1: Distribusi 5 kelas asli dataset UCI Nursery dibandingkan skema 4 kelas yang disederhanakan.](figures/fig_1.png)  
*Gambar 1. Distribusi 5 kelas asli dataset UCI Nursery dibandingkan skema 4 kelas yang disederhanakan.*

---

## 4. Metode dan Justifikasi Pemilihan

Kami mengusulkan arsitektur **Hierarchical Rule-Based Expert System** yang memadukan efisiensi akuisisi aturan berbasis data dengan transparansi mesin inferensi logis mandiri.

### 4.1 Akuisisi Aturan Berbasis Decision Tree ID3 (Offline)
Untuk menghindari penyusunan aturan secara subjektif, modul src/dt_rule_extraction.py menginduksi pohon keputusan **ID3** menggunakan *Entropy* dan *Information Gain* (IG) pada 4 kelas target (*Root Entropy* = 1,7151 bit; *Sub-tree Entropy* pada health != not_recom = 1,1953 bit).

Kami membandingkan **Tree A** (8 atribut penuh, 32 daun dengan 24 daun memakai parents) melawan **Tree B** (7 atribut *fairness-aware* tanpa parents, 32 daun dengan 0 daun memakai parents). Selanjutnya diterapkan tiga teknik transformasi Quinlan [7]: (1) *Confidence-Threshold Pruning* (τ = 70%) yang memangkas 12 daun ambigu menjadi undecided; (2) *Sub-tree Refactoring* membentuk 8 aturan fakta antara (R1–R8); dan (3) *Condition Dropping* pada R14 untuk menjaga total aturan tetap 15 sekaligus menciptakan skenario uji konflik alami terhadap aturan spesifik R11.

![Gambar 2: Perbandingan Information Gain ID3 pada Level 0 dan sub-pohon health != not_recom.](figures/fig_2.png)  
*Gambar 2. Perbandingan Information Gain ID3 pada Level 0 (N = 12.960) dan sub-pohon health != not_recom (N = 8.640).*

### 4.2 Knowledge Base Hierarkis 2 Lapisan (R1–R15)
Berbeda dengan aturan datar 1 lapis yang hanya mencakup < 2% ruang keadaan, struktur 2 lapisan terinspirasi DEX [1] memisahkan 8 aturan Lapisan 1 (R1–R8) untuk menurunkan fakta antara (status_kesehatan, kondisi_asuh, kondisi_sosial, kondisi_ekonomi) dan 7 aturan Lapisan 2 (R9–R15) untuk menetapkan keputusan akhir. Bobot *Salience* aturan Lapisan 2 ditetapkan secara objektif berbasis tingkat kemurnian (*purity*) daun Decision Tree. Daftar lengkap 15 aturan disajikan pada **Lampiran A**.

### 4.3 Mesin Inferensi Mandiri (src/inference_engine.py)
Seluruh mesin inferensi dibangun 100% mandiri menggunakan pustaka standar Python:
- **Agenda-Driven Indexed Forward Chaining (O(N + K)):** Terinspirasi Dowling–Gallier [3] dan *Alpha-Memory* Rete [4]. Sistem membangun *Inverted Fact-to-Rule Index* sekali di awal dan melacak unsatisfied_count tiap aturan sehingga setiap fakta baru di antrean agenda hanya memeriksa aturan yang relevan.
- **Naive Iterative Scan Forward Chaining (O(R² · P)):** Diimplementasikan sebagai baseline pembanding yang memindai ulang seluruh aturan pada setiap siklus.
- **Hierarchical Conflict Resolution:** Menggabungkan *Refractoriness* (cegah pemicuan ulang), *Salience* (prioritas *purity*), *Specificity* (jumlah klausa AND), *Recency* (timestamp fakta terbaru), dan *Rule Order* sebagai pemecah seri terakhir [5].
- **Memoized Goal-Driven Backward Chaining (Pengayaan):** Pembuktian hipotesis tunggal dari *goal* ke fakta awal dengan *memoization cache*, *cycle guard* (active_goals), dan evaluasi *short-circuit*.
- **Dual-Mode Explanation Facility:** Menyediakan **HOW Trace** (jejak tiap langkah, *conflict set*, dan resolusi konflik) serta **WHY-NOT Diagnostics** (daftar aturan terdekat dan premis kurang saat undecided).

---

## 5. Rancangan Eksperimen

Untuk memenuhi ketentuan pengujian fungsional dan pembandingan metode, dirancang **7 kasus uji terstruktur** (TC-01–TC-07, melebihi syarat minimal 5 kasus) dan **4 skenario eksperimen pembanding**:
1. **Verifikasi 7 Kasus Uji Standar:** Mencakup kasus normal (TC-01–TC-03), veto kesehatan (TC-04), **konflik aturan** R11 vs R14 (TC-05), **aturan tidak terpenuhi/terpangkas** (TC-06), dan **fakta input tidak lengkap** (TC-07).
2. **Eksperimen 1 (Efisiensi Engine):** Membandingkan *Naive Iterative FC* vs *Agenda-Driven Indexed FC* pada seluruh 12.960 data UCI Nursery berdasarkan total evaluasi premis, iterasi, waktu eksekusi, dan kesamaan keputusan.
3. **Eksperimen 2 (Resolusi Konflik & Order-Invariance):** Membandingkan strategi hierarchical, specificity_only, dan rule_ordering pada seluruh kasus konflik dengan 5 konfigurasi urutan KB (Normal, Dibalik, dan 3 urutan acak dengan RANDOM_SEED=42).
4. **Eksperimen 3 (Validasi Akuisisi DT):** Membandingkan Tree A vs Tree B dan sensitivitas ambang *pruning* τ ∈ {60%, 70%, 80%}.
5. **Eksperimen 4 (Pengayaan FC vs BC):** Membandingkan efisiensi *Indexed FC* vs *Memoized Backward Chaining* pada 500 sampel acak untuk query keputusan(spec_prior) dan keputusan(not_recom).

---

## 6. Hasil dan Evaluasi

### 6.1 Kebenaran Inferensi pada 7 Kasus Uji dan Unit Tests
Seluruh **36 unit test** (45 subtest) pada tests/ lulus 100% (pytest -v), dan seluruh 7 kasus uji standar (TC-01–TC-07) menghasilkan keputusan, jejak Lapisan 1, status konflik, serta diagnostik *WHY-NOT* yang 100% sesuai harapan pada kedua mesin (*Indexed FC* dan *Naive FC*). Ringkasan jejak inferensi kasus kritis disajikan pada **Lampiran B**.

### 6.2 Hasil Eksperimen 1: Efisiensi Mesin Inferensi (N = 12.960)
Tabel 1 dan Gambar 3 menunjukkan bahwa *Agenda-Driven Indexed FC* menghasilkan keputusan **100,00% identik** (12.960/12.960) dengan *Naive Iterative FC*, namun memangkas jumlah evaluasi premis dari 1.006.704 menjadi hanya 152.928 (**reduksi 84,81%**) dengan percepatan waktu eksekusi **1,35×**.

**Tabel 1. Perbandingan Efisiensi Naive Iterative FC vs Agenda-Driven Indexed FC pada 12.960 Instansi**

| Mesin Inferensi | Total Eval. Premis | Rata-rata / Kasus | Rata-rata Iterasi | Total Waktu (ms) |
| :--- | ---: | ---: | ---: | ---: |
| Naive Iterative FC (Baseline) | 1.006.704 | 77,68 | 4,31 | 1.062,88 |
| Agenda-Driven Indexed FC (Usulan) | **152.928** | **11,80** | 4,31 | **788,64** |

![Gambar 3: Perbandingan total evaluasi premis dan waktu eksekusi Naive FC vs Indexed FC pada 12.960 data.](figures/fig_3.png)  
*Gambar 3. Perbandingan total evaluasi premis dan waktu eksekusi Naive FC vs Indexed FC pada 12.960 data.*

### 6.3 Hasil Eksperimen 2: Konsistensi Resolusi Konflik (576 Kasus)
Sebanyak **576 instansi (4,44%)** memicu konflik antara R11 (spec_prior, Salience 93, Specificity 3) dan R14 (priority, Salience 78, Specificity 2). Seperti terlihat pada Gambar 4, strategi hierarchical dan specificity_only mempertahankan **100,0% Order-Invariance** di seluruh 5 urutan KB. Sebaliknya, rule_ordering jatuh ke **0,0% Order-Invariance** pada urutan Dibalik dan Acak #1—mendegradasi seluruh 576 kasus darurat spec_prior menjadi priority.

![Gambar 4: Order-Invariance Score (%) pada 576 kasus konflik di berbagai pengacakan urutan aturan.](figures/fig_4.png)  
*Gambar 4. Order-Invariance Score (%) pada 576 kasus konflik di berbagai pengacakan urutan aturan.*

### 6.4 Hasil Eksperimen 4: Forward Chaining vs Memoized Backward Chaining
Pada 500 sampel acak (RANDOM_SEED=42), *Memoized Backward Chaining* mencapai kesamaan hasil **100,0%** dengan *Indexed FC*, tetapi jauh lebih hemat untuk query tunggal: pada query keputusan(spec_prior) membutuhkan **5,44 ms** dibanding FC **26,33 ms** (4,84× lebih cepat), dan pada query keputusan(not_recom) hanya memeriksa rata-rata **2,00 aturan** dalam **3,45 ms** dibanding FC **26,37 ms** (7,64× lebih cepat).

### 6.5 Cakupan Aturan (*Rule Coverage*) dan Profil undecided
Pada seluruh 12.960 data UCI Nursery, 15 aturan berhasil mencakup **10.368 instansi (80,00%)** dengan distribusi: not_recom = 4.320 (33,33%), priority = 3.552 (27,41%), spec_prior = 2.304 (17,78%), recommend = 192 (1,48%), dan undecided = **2.592 (20,00%)**.

Perbandingan deskriptif (bukan validasi kebijakan resmi) pada 10.368 data tercakup menunjukkan kesesuaian sebesar **9.354 / 10.368 (90,22%)** terhadap label_4class tanpa menggunakan atribut parents. Sementara itu, 2.592 kasus undecided terdiri atas 1.440 instansi dengan has_nurs=improper (864 health=priority + 576 health=recommended) serta 1.152 instansi dengan health=recommended dan has_nurs kritis/sangat kritis yang sosialnya tidak bermasalah.

![Gambar 5: Distribusi keputusan sistem pakar pada 12.960 data dan matriks perbandingan deskriptif pada 10.368 data tercakup.](figures/fig_5.png)  
*Gambar 5. Distribusi keputusan sistem pakar pada 12.960 data dan matriks perbandingan deskriptif pada 10.368 data tercakup.*

---

## 7. Analisis Kesalahan dan Keterbatasan

1. **Fairness–Accuracy Trade-off:** Penghapusan atribut parents demi keadilan non-diskriminatif menjelaskan mayoritas selisih deskriptif 9,78% (1.014/10.368 data). Contohnya pada cabang R15 (recommend), kemurnian tanpa parents adalah 66,67% (128/192), padahal kemurniannya mencapai 100,00% (128/128) jika parents != great_pret.
2. **Brittleness (Kekakuan Batas Kategori):** Sistem berbasis aturan logika tegas (*crisp logic*) tidak memiliki transisi halus. Nilai tengah has_nurs=improper tidak masuk kategori darurat maupun memadai, sehingga langsung memicu status undecided bila tidak disertai social=problematic.
3. **Ketiadaan Penalaran Probabilistik:** Aturan logika tidak memodelkan derajat ketidakpastian (*posterior probability*) seperti Naive Bayes atau Bayesian Network.
4. **Knowledge Acquisition Bottleneck:** Meskipun terbantu oleh ID3, penambahan atribut baru secara eksponensial akan memperumit pemeliharaan basis aturan manual.

---

## 8. Aspek Etika dan Pengungkapan Penggunaan AI Generatif

- **Status Prototipe Akademik:** Seluruh aturan R1–R15 adalah prototipe pembelajaran mahasiswa dan **bukan** kebijakan resmi pemerintah/sekolah maupun validasi aturan asli dataset UCI Nursery. Sistem tidak boleh dipakai untuk seleksi peserta didik nyata.
- **Mitigasi Bias & Human-in-the-Loop:** Atribut parents sengaja dikecualikan agar prioritas pendidikan anak berfokus pada indikator kesejahteraan objektif. Kasus abu-abu (20,00%) dikembalikan secara jujur sebagai undecided disertai *WHY-NOT Diagnostics* agar ditinjau manusia.
- **Pengungkapan Penggunaan AI Generatif:** Dalam pengerjaan proyek ini, asisten AI generatif dimanfaatkan secara bertanggung jawab untuk membantu perancangan struktur kode, penulisan unit test, penyusunan dokumentasi, dan pemformatan laporan. Seluruh logika algoritme, eksperimen, hasil numerik, dan verifikasi kode telah diperiksa, dijalankan ulang, dan dipahami oleh seluruh anggota kelompok.

---

## 9. Kesimpulan

Proyek ini berhasil membangun prototipe *Hierarchical Rule-Based Expert System* mandiri dalam Python untuk Topik 3 KOM1327. Kombinasi ekstraksi aturan **Decision Tree ID3** (15 aturan 2 lapisan), **Agenda-Driven Indexed Forward Chaining**, dan **Hierarchical Conflict Resolution** terbukti mencapai kebenaran deduktif 100% pada 7 kasus uji, mereduksi evaluasi premis sebesar **84,81%**, mencapai **100% order-invariance** pada 576 kasus konflik, serta mencakup **80,00%** ruang data UCI Nursery dengan tetap menjaga transparansi melalui *HOW Trace*, *WHY-NOT Diagnostics*, dan status undecided.

---

## Daftar Pustaka

1. Bohanec, M., & Rajkovič, V. (1990). DEX: An expert system shell for decision support. *Sistemica*, 1(1), 145–157.
2. Bohanec, M., & Zupan, B. (1997). *Nursery* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5P88W
3. Dowling, W. F., & Gallier, J. H. (1984). Linear-time algorithms for testing the satisfiability of propositional Horn formulae. *The Journal of Logic Programming*, 1(3), 267–284.
4. Forgy, C. L. (1982). Rete: A fast algorithm for the many pattern/many object pattern match problem. *Artificial Intelligence*, 19(1), 17–37.
5. Giarratano, J. C., & Riley, G. D. (2005). *Expert Systems: Principles and Programming* (4th ed.). Thomson Course Technology.
6. Olave, M., Rajkovič, V., & Bohanec, M. (1989). An application for admission in public school systems. In *Expert Systems in Public Administration* (pp. 145–160). Elsevier.
7. Quinlan, J. R. (1987). Generating production rules from decision trees. In *Proc. 10th International Joint Conference on Artificial Intelligence (IJCAI-87)* (pp. 304–307).
8. Rudin, C. (2019). Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead. *Nature Machine Intelligence*, 1(5), 206–215.
9. Russell, S., & Norvig, P. (2020). *Artificial Intelligence: A Modern Approach* (4th ed.). Pearson.

---

## Lampiran A — Spesifikasi Lengkap Knowledge Base (15 Aturan R1–R15)

| ID | Lapis | Aturan Logika (IF <Premis> THEN <Konklusi>) | Salience | Specificity |
| :---: | :---: | :--- | :---: | :---: |
| R1 | L1 | IF health(not_recom) THEN status_kesehatan(ditolak) | 100 | 1 |
| R2 | L1 | IF health(priority) THEN status_kesehatan(prioritas_medis) | 85 | 1 |
| R3 | L1 | IF health(recommended) THEN status_kesehatan(layak) | 80 | 1 |
| R4 | L1 | IF (has_nurs(critical) OR has_nurs(very_crit)) THEN kondisi_asuh(darurat) | 85 | 1 |
| R5 | L1 | IF (has_nurs(proper) OR has_nurs(less_proper)) THEN kondisi_asuh(memadai) | 75 | 1 |
| R6 | L1 | IF (social(nonprob) OR social(slightly_prob)) THEN kondisi_sosial(stabil) | 75 | 1 |
| R7 | L1 | IF housing(convenient) AND finance(convenient) THEN kondisi_ekonomi(stabil) | 70 | 2 |
| R8 | L1 | IF (housing(less_conv) OR housing(critical) OR finance(inconv)) THEN kondisi_ekonomi(tertekan) | 70 | 1 |
| R9 | L2 | IF status_kesehatan(ditolak) THEN keputusan(not_recom) | **100** | 1 |
| R10 | L2 | IF status_kesehatan(prioritas_medis) AND kondisi_asuh(darurat) THEN keputusan(spec_prior) | **95** | 2 |
| R11 | L2 | IF status_kesehatan(layak) AND kondisi_asuh(darurat) AND social(problematic) THEN keputusan(spec_prior) | **93** | 3 |
| R12 | L2 | IF status_kesehatan(layak) AND kondisi_asuh(memadai) AND kondisi_sosial(stabil) AND kondisi_ekonomi(tertekan) THEN keputusan(priority) | **86** | 4 |
| R13 | L2 | IF status_kesehatan(prioritas_medis) AND kondisi_asuh(memadai) THEN keputusan(priority) | **80** | 2 |
| R14 | L2 | IF status_kesehatan(layak) AND social(problematic) THEN keputusan(priority) | **78** | 2 |
| R15 | L2 | IF status_kesehatan(layak) AND kondisi_asuh(memadai) AND kondisi_sosial(stabil) AND kondisi_ekonomi(stabil) THEN keputusan(recommend) | **70** | 4 |

---

## Lampiran B — Ringkasan Jejak Inferensi (*HOW Trace* & *WHY-NOT*) 7 Kasus Uji

| Kode | Skenario | Jejak Aturan Terpicu / Diagnostik Utama | Keputusan |
| :---: | :--- | :--- | :---: |
| TC-01 | Normal (Rekomendasi) | R3 → R5 → R6 → R7 → R15 | recommend |
| TC-02 | Prioritas (Ekonomi) | R3 → R5 → R6 → R8 → R12 | priority |
| TC-03 | Darurat Asuh & Medis | R2 → R4 → R6 → R7 → R10 | spec_prior |
| TC-04 | Veto Kesehatan | R1 → R9 (Salience 100), R4, R8 | not_recom |
| TC-05 | Konflik (R11 vs R14) | R4 → R3 → R11 menang atas R14 (Salience 93 vs 78, Spec 3 vs 2) | spec_prior |
| TC-06 | Tidak Terpenuhi | R3, R6, R7 terpicu; *WHY-NOT*: R15 kurang kondisi_asuh(memadai) | undecided |
| TC-07 | Fakta Tidak Lengkap | Hanya R8 terpicu; *WHY-NOT*: R14 kurang status_kesehatan(layak) | undecided |
