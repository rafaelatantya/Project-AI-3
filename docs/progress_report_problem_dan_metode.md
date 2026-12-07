# Progress Report: Problem Understanding, Kajian Literatur, dan Rancangan Metode Optimal
## Proyek Akhir Kecerdasan Buatan (KOM1327) — Topik 3: Sistem Pakar Berbasis Aturan dan Inferensi Logis

> **Program Studi Ilmu Komputer — IPB University**  
> **Tahun Akademik:** 2026/2027  
> **Topik:** Topik 3 — Sistem Pakar Berbasis Aturan dan Inferensi Logis (*CLO3 & CLO6*)  
> **Kelompok:** 17  
> **Fokus Dokumen:** Pemahaman Masalah Mendalam (*Problem Understanding* & Audit Empiris Dataset), Sintesis Literatur Ilmiah, **Akuisisi Aturan Berbasis Decision Tree (ID3 & Quinlan 1987)**, Rancangan Mesin Inferensi Efisien & Resolusi Konflik, serta Rancangan Kasus Uji & Eksperimen.

---

## Daftar Isi
1. [Bagian 1: Problem Understanding (Pemahaman Masalah & Audit Data)](#1-problem-understanding-pemahaman-masalah--audit-data)
2. [Bagian 2: Kajian Literatur Pendukung](#2-kajian-literatur-pendukung)
3. [Bagian 3: Eksplorasi Alternatif & Pemilihan Metode Paling Efisien dan Efektif](#3-eksplorasi-alternatif--pemilihan-metode-paling-efisien-dan-efektif)
4. [Bagian 4: Akuisisi Aturan via Decision Tree, Arsitektur, & Basis Pengetahuan (15 Aturan)](#4-akuisisi-aturan-via-decision-tree-arsitektur--basis-pengetahuan-15-aturan)
5. [Bagian 5: Rancangan Kasus Uji (*Test Cases*), Eksperimen Pembanding, dan Evaluasi](#5-rancangan-kasus-uji-test-cases-eksperimen-pembanding-dan-evaluasi)
6. [Daftar Pustaka](#6-daftar-pustaka)

---

## 1. Problem Understanding (Pemahaman Masalah & Audit Data)

### 1.1 Latar Belakang Masalah & Konteks Domain
Lembaga pendidikan anak usia dini (*nursery school*) maupun layanan pendidikan publik sering menghadapi masalah kelebihan pendaftar (*excessive enrollment*) dibanding daya tampung yang tersedia. Dalam situasi keterbatasan kuota, panitia penerimaan harus menentukan **tingkat rekomendasi atau prioritas penerimaan** berdasarkan berbagai faktor kondisi anak dan keluarga secara adil, konsisten, dan dapat dipertanggungjawabkan.

Studi kasus proyek ini menggunakan atribut dan instansi dari **UCI Nursery Dataset** (Bohanec & Zupan, 1997). Berdasarkan dokumentasi resmi dataset (`nursery.names`) dan publikasi aslinya (Olave et al., 1989; Bohanec & Rajkovič, 1990), dataset ini diturunkan dari sistem pendukung keputusan berbasis aturan **DEX (*Decision EXpert*)** yang dirancang bersama **13 pakar domain** di Ljubljana, Slovenia pada tahun 1980-an. Tantangan utama saat itu bukan sekadar mengurutkan pendaftar, melainkan **memberikan penjelasan objektif (*objective explanation*) kepada keluarga yang pendaftarannya ditolak atau ditunda**.

Dalam perspektif Kecerdasan Buatan modern, kasus seleksi pendidikan termasuk ke dalam kategori **keputusan berdampak tinggi (*high-stakes decision-making*)**. Penggunaan model *black-box* murni (seperti jaringan saraf dalam tanpa penjelasan eksplisit) menyulitkan audit keadilan dan hak sanggah (*contestability*) bagi pendaftar. Sebagaimana ditekankan oleh Rudin (2019), domain berisiko tinggi menuntut model yang **secara inheren dapat diinterpretasi (*inherently interpretable*)**, salah satunya melalui **Sistem Pakar Berbasis Aturan (*Rule-Based Expert System*)** yang setiap langkah penalarannya dapat ditelusuri (*traceable*).

Namun, penyusunan aturan sistem pakar secara manual semata rentan terhadap *knowledge acquisition bottleneck* dan subjektivitas (*"aturan ini dasar penentuannya dari mana?"*). Oleh karena itu, mengacu pada metode klasik **Quinlan (1987)**, kami menggunakan **Decision Tree (algoritme ID3 berbasis Entropy & Information Gain)** secara *offline* untuk mengekstrak struktur pemisahan paling informatif dari data UCI Nursery, kemudian mentransformasikan cabang-cabang pohon yang valid menjadi **15 aturan IF–THEN hierarkis** yang dieksekusi oleh mesin inferensi **Forward Chaining** mandiri.

```mermaid
flowchart LR
    subgraph Masalah_Nyata["Konteks Masalah Domain"]
        P1["Keterbatasan Kuota Pendidikan vs Banyaknya Pendaftar"]
        P2["Kebutuhan Dasar Objektif di Balik Penyusunan Aturan"]
        P3["Tuntutan Konsistensi & Transparansi Alasan Keputusan"]
    end

    subgraph Solusi_AI["Pendekatan AI Topik 3 (CLO3 & CLO6)"]
        S0["Akuisisi Aturan Offline: Decision Tree ID3 (Information Gain + Quinlan 1987)"]
        S1["Basis Pengetahuan: 15 Aturan Logika IF-THEN Hierarkis"]
        S2["Mesin Inferensi Mandiri: Indexed Forward Chaining + Conflict Resolution"]
        S3["Fasilitas Penjelasan: HOW Trace & WHY-NOT Diagnostics"]
    end

    subgraph Luaran["Output Sistem"]
        O1["Keputusan Prioritas (not_recom / spec_prior / priority / recommend / undecided)"]
        O2["Jejak Inferensi Multi-Langkah & Deteksi Konflik"]
    end

    P1 --> S0
    P2 --> S0
    S0 --> S1
    P3 --> S3
    S1 --> S2
    S2 --> S3
    S2 --> O1
    S3 --> O2
```
*Gambar 1. Pemetaan permasalahan domain menuju solusi akuisisi aturan berbasis Decision Tree dan Sistem Pakar Berbasis Aturan.*

---

### 1.2 Audit Empiris Dataset UCI Nursery (`nursery.data` & `nursery.names`)
Berdasarkan ekstraksi dan eksplorasi langsung terhadap berkas [nursery.data](file:///c:/Users/azali/Documents/college/Semester%205/AI/proyek/data/nursery.data), [nursery.names](file:///c:/Users/azali/Documents/college/Semester%205/AI/proyek/data/nursery.names), dan [nursery.c45-names](file:///c:/Users/azali/Documents/college/Semester%205/AI/proyek/data/nursery.c45-names), ditemukan sejumlah karakteristik struktural penting yang menjadi dasar perancangan sistem:

1. **Ruang Keadaan Kartesian Penuh (*Complete Attribute Space*):**
   Dataset terdiri atas tepat **12.960 instansi** tanpa nilai hilang (*0 missing values*), yang merupakan hasil kali Kartesian penuh dari 8 atribut kategorikal:
   $$3 \times 5 \times 4 \times 4 \times 3 \times 2 \times 3 \times 3 = 12.960 \text{ kombinasi unik}$$
2. **Temuan Audit Inkonsistensi Penulisan Dokumentasi vs Data Mentah:**
   Pada berkas dokumentasi `nursery.names` (baris 88), salah satu nilai atribut `social` tertulis `non-prob` (menggunakan tanda hubung), sedangkan di dalam data aktual `nursery.data` dan `nursery.c45-names` tertulis **`nonprob`** (tanpa tanda hubung). Selain itu, baris terakhir (`baris ke-12.961`) pada `nursery.data` merupakan baris kosong (*trailing newline*). Temuan audit ini penting agar *parser* fakta tidak mengalami kegagalan pencocokan string (*string mismatch*).
3. **Ketimpangan Ekstrem (*Extreme Class Imbalance*) pada Label Asli:**
   Distribusi 5 label asli pada `nursery.data` sangat tidak merata:
   - `not_recom`: **4.320 instansi (33,33%)**
   - `priority`: **4.266 instansi (32,92%)**
   - `spec_prior`: **4.044 instansi (31,20%)**
   - `very_recom`: **328 instansi (2,53%)**
   - `recommend`: **hanya 2 instansi (0,015%)**!
4. **Sifat Deterministik Atribut Kesehatan (`health`):**
   Hasil tabulasi silang menunjukkan bahwa **100% dari 4.320 instansi** yang memiliki `health = not_recom` berlabel `not_recom`, dan **0 instansi** dengan `health` bernilai `recommended` atau `priority` yang berlabel `not_recom`. Artinya, atribut `health` bertindak sebagai syarat kelayakan mutlak (*hard veto constraint*) pada struktur keputusan domain.
5. **Struktur Konsep Hierarkis yang Dihilangkan dari Tabel Datar:**
   Dokumentasi `nursery.names` menjelaskan bahwa model pakar aslinya sebenarnya memiliki **4 konsep antara (*intermediate concepts*)**: `EMPLOY`, `STRUCTURE`, `STRUCT_FINAN`, dan `SOC_HEALTH`, namun kolom konsep antara tersebut sengaja dihapus ketika dipublikasikan ke repositori UCI. Hal ini memberi petunjuk ilmiah yang sangat kuat: **merekonstruksi fakta antara (*intermediate facts*) adalah kunci utama untuk memodelkan domain ini secara ringkas, efektif, dan berantai (*multi-step chaining*)**.

```mermaid
flowchart TD
    subgraph DEX_Asli["Struktur Konsep Asli DEX (Bohanec & Rajkovic, 1990)"]
        N["NURSERY (Keputusan Akhir)"]
        E["EMPLOY"]
        SF["STRUCT_FINAN"]
        SH["SOC_HEALTH"]
        ST["STRUCTURE"]

        N --- E
        N --- SF
        N --- SH
        E --- A1["parents (3)"]
        E --- A2["has_nurs (5)"]
        SF --- ST
        SF --- A5["housing (3)"]
        SF --- A6["finance (2)"]
        ST --- A3["form (4)"]
        ST --- A4["children (4)"]
        SH --- A7["social (3)"]
        SH --- A8["health (3)"]
    end
```
*Gambar 2. Hierarki konsep asli pada model DEX yang mendasari dataset UCI Nursery (`nursery.names`).*

---

### 1.3 Spesifikasi Atribut Input & Penyederhanaan Kelas Rekomendasi

#### A. Definisi 8 Atribut Input (Notasi Predikat Sederhana)
Seluruh atribut input direpresentasikan sebagai fakta predikat satu argumen `atribut(nilai)` (atau ekuivalen proposisional `atribut = nilai`):

| No | Atribut | Kardinalitas | Nilai Domain Valid (di `nursery.data`) | Interpretasi pada Skenario Pendidikan | Contoh Fakta Predikat |
| :---: | :--- | :---: | :--- | :--- | :--- |
| 1 | `parents` | 3 | `usual`, `pretentious`, `great_pret` | Kondisi tuntutan/situasi pekerjaan orang tua *(diaudit di Tree A, tidak dipakai di Tree B)* | `parents(usual)` |
| 2 | `has_nurs` | 5 | `proper`, `less_proper`, `improper`, `critical`, `very_crit` | Kelayakan pengasuhan anak saat ini di rumah/tempat lain | `has_nurs(very_crit)` |
| 3 | `form` | 4 | `complete`, `completed`, `incomplete`, `foster` | Kelengkapan struktur keluarga / pengasuhan wali | `form(foster)` |
| 4 | `children` | 4 | `1`, `2`, `3`, `more` | Jumlah tanggungan anak dalam keluarga | `children(more)` |
| 5 | `housing` | 3 | `convenient`, `less_conv`, `critical` | Kelayakan kondisi hunian tempat tinggal | `housing(critical)` |
| 6 | `finance` | 2 | `convenient`, `inconv` | Kestabilan kemampuan finansial keluarga | `finance(inconv)` |
| 7 | `social` | 3 | `nonprob`, `slightly_prob`, `problematic` | Kondisi dinamika/masalah sosial keluarga | `social(problematic)` |
| 8 | `health` | 3 | `recommended`, `priority`, `not_recom` | Rekomendasi medis/kesehatan anak untuk masuk sekolah | `health(priority)` |

#### B. Justifikasi Penyederhanaan Klasifikasi Output (Tugas Wajib 1)
Sesuai tugas wajib pertama (*"Tetapkan klasifikasi rekomendasi/prioritas pada skenario pendidikan yang disederhanakan"*), hasil audit data menunjukkan bahwa kelas `recommend` pada dataset asli hanya berjumlah **2 baris (0,015%)** dan `very_recom` berjumlah **328 baris (2,53%)**. Mempertahankan pemisahan keduanya dalam basis aturan kecil (10–15 aturan) tidak efisien dan tidak bermakna secara praktis.

Oleh karena itu, ditetapkan **4 kelas keputusan utama** (dengan `recommend` + `very_recom` digabung menjadi `recommend`, berjumlah **330 instansi / 2,55%**) ditambah **1 status diagnostik eksplisit**:

```mermaid
flowchart LR
    subgraph Label_Dataset_Asli["5 Kelas Dataset UCI Nursery (12.960 Data)"]
        L1["not_recom: 4.320 (33,33%)"]
        L2["spec_prior: 4.044 (31,20%)"]
        L3["priority: 4.266 (32,92%)"]
        L4["very_recom: 328 (2,53%)"]
        L5["recommend: 2 (0,02%)"]
    end

    subgraph Skema_Proyek["Skema Skenario Pendidikan Disederhanakan (Prototipe Topik 3)"]
        P1["keputusan(not_recom): Tidak Direkomendasikan / Belum Memenuhi Syarat Medis"]
        P2["keputusan(spec_prior): Prioritas Khusus (Darurat Pengasuhan + Medis/Sosial)"]
        P3["keputusan(priority): Prioritas Reguler (Butuh Dukungan Asuh / Sosial-Ekonomi)"]
        P4["keputusan(recommend): Rekomendasi Reguler (Layak & Kondisi Keluarga Stabil)"]
        P5["status(undecided): Cabang Ambigu (Purity < 70%) / Di Luar Cakupan 15 Aturan"]
    end

    L1 -. "Acuan Konseptual" .-> P1
    L2 -. "Acuan Konseptual" .-> P2
    L3 -. "Acuan Konseptual" .-> P3
    L4 -. "Digabung Konseptual" .-> P4
    L5 -. "Digabung Konseptual" .-> P4
```
*Gambar 3. Penyederhanaan skema klasifikasi prioritas pendidikan beserta penambahan status eksplisit `undecided`.*

---

### 1.4 Analisis Konteks Etika dan Batasan Sistem
1. **Mitigasi Bias Sosial-Pekerjaan (`parents`) melalui Perbandingan Tree A vs Tree B:**
   Pada dataset asli era 1980-an, atribut `parents` memiliki kategori `usual`, `pretentious`, dan `great_pret` yang ketika dilatih menggunakan Decision Tree penuh (Tree A) mendominasi percabangan level 2 (`IG = 0,1686–0,6559`). Dalam etika pendidikan kontemporer, memprioritaskan akses pendidikan anak berdasarkan label subjektif status/prestise pekerjaan orang tua melanggar prinsip **keadilan (*fairness*) dan non-diskriminasi**. Oleh sebab itu, kami melakukan *fairness-aware feature exclusion* dengan mengekstrak aturan dari **Tree B (7 atribut tanpa `parents`)** sehingga aturan berfokus murni pada indikator objektif kesejahteraan anak (`health`, `has_nurs`, `social`, `housing`, `finance`).
2. **Kejujuran Epistemik melalui *Confidence-Threshold Pruning* ($\tau = 70\%$) dan Status `undecided`:**
   Dengan batasan maksimal 10–15 aturan pada 12.960 kemungkinan kombinasi, memaksakan daun pohon yang memiliki kemurnian rendah (*purity* 54%–66%) menjadi aturan pasti justru menyesatkan. Cabang ambigu tersebut secara sadar dipangkas dan dikembalikan sebagai **`undecided`** agar ditinjau oleh manusia (*human-in-the-loop*).
3. **Batas Validitas Prototipe Akademik:**
   Aturan yang diekstrak dari Decision Tree merupakan prototipe akademik untuk mendemonstrasikan akuisisi pengetahuan objektif pada sistem pakar, **bukan** kebijakan resmi pemerintah/sekolah dan tidak boleh digunakan untuk seleksi peserta didik nyata. Perbandingan output dengan label UCI Nursery hanya digunakan sebagai tolok ukur deskriptif kinerja ekstraksi aturan, bukan validasi kebijakan asli.

---

## 2. Kajian Literatur Pendukung

Berikut adalah sintesis literatur ilmiah yang menjadi landasan teoretis akuisisi aturan berbasis pohon keputusan, representasi pengetahuan, efisiensi mesin inferensi, strategi resolusi konflik, dan etika sistem:

| No | Literatur Utama | Kontribusi Konsep / Algoritme | Implikasi pada Desain Proyek Topik 3 |
| :---: | :--- | :--- | :--- |
| 1 | **Forgy (1982)** — *Artificial Intelligence* | Memperkenalkan algoritme **Rete** dan pengindeksan memori alfa (*Alpha-Memory / Fact-to-Rule Indexing*) untuk menghindari pencocokan ulang seluruh aturan di setiap siklus. | Menginspirasi penggunaan **Inverted Fact Index** pada mesin *Forward Chaining* mandiri agar pencarian aturan yang relevan tidak perlu memindai seluruh aturan dari nol setiap iterasi. |
| 2 | **Dowling & Gallier (1984)** — *J. Logic Programming* | Membuktikan bahwa pengujian keterpenuhan dan *forward chaining* pada klausa Horn proposisional dapat diselesaikan dalam **waktu linear $O(N)$** menggunakan *clause premise counter* dan *agenda queue*. | Menjadi fondasi matematis algoritme **Agenda-Driven Forward Chaining** (`PL-FC-Entails?`) yang jauh lebih efisien dibanding *Naive Forward Chaining* berulang $O(R^2 \cdot P)$. |
| 3 | **Quinlan (1987)** — *IJCAI-87* (*"Generating Production Rules from Decision Trees"*) | Merumuskan metode standar mengekstrak aturan `IF–THEN` yang valid dari Decision Tree melalui **pemangkasan cabang lemah**, **penghapusan kondisi redundan (*condition dropping*)**, dan **urutan resolusi konflik berbasis akurasi/kemurnian aturan**. | Menjadi **landasan metodologis utama** akuisisi `R1`–`R15` secara objektif dari data UCI Nursery, penentuan bobot *Salience* berbasis *Purity*, serta penciptaan konflik terkontrol akibat *condition dropping*. |
| 4 | **Quinlan (1993)** — *C4.5: Programs for Machine Learning* | Mengembangkan ekstraksi *production rulesets* dari pohon keputusan berbasis *Information Gain* dan evaluasi *confidence/purity* tiap aturan. | Mendukung pembobotan prioritas aturan berdasarkan metrik *Support* dan *Purity* pada daun/cabang pohon keputusan. |
| 5 | **Olave, Rajkovič, & Bohanec (1989)** — *Expert Systems in Public Administration* | Studi kasus asli penerapan sistem pakar untuk penerimaan siswa sekolah negeri di Ljubljana guna menghasilkan penjelasan objektif. | Memberikan landasan kontekstual domain pendidikan dan pentingnya fasilitas penjelasan (*Explanation Facility*). |
| 6 | **Bohanec & Rajkovič (1990)** — *Sistemica* | Merumuskan kerangka **DEX (*Decision EXpert*)**: sistem pakar multi-atribut berbasis pohon konsep hierarkis kualitatif. | Menginspirasi refaktorisasi sub-pohon menjadi **Basis Pengetahuan Hierarkis 2 Lapisan** (Fakta Input $\rightarrow$ Fakta Antara $\rightarrow$ Keputusan). |
| 7 | **Zupan, Bohanec, Bratko, & Demšar (1997)** — *ICML-97* | Menunjukkan bagaimana **dekomposisi fungsi (*function decomposition*)** pada dataset UCI Nursery mereduksi kompleksitas kombinatorial aturan secara drastis dibanding representasi datar. | Membuktikan secara matematis mengapa penggabungan atribut bernilai ekuivalen (*intermediate predicates*) menghasilkan cakupan efektif pada batas 10–15 aturan. |
| 8 | **Giarratano & Riley (2005)** — *Expert Systems: Principles and Programming* | Merumuskan arsitektur standar sistem produksi (CLIPS/OPS5) serta strategi **Conflict Resolution**: *Refractoriness*, *Salience*, *Specificity*, *LEX*, dan *MEA*. | Menjadi acuan utama implementasi modul **Conflict Resolver** dan eksperimen pembanding antar-strategi resolusi konflik. |
| 9 | **Negnevitsky (2011)** — *Artificial Intelligence: A Guide to Intelligent Systems* | Membandingkan karakteristik *data-driven* (*Forward Chaining*) vs *goal-driven* (*Backward Chaining*) serta manajemen konflik basis aturan. | Menjadi dasar kombinasi **Forward Chaining** (inferensi klasifikasi utama) dan **Backward Chaining** (pengayaan verifikasi hipotesis spesifik). |
| 10 | **Rudin (2019)** — *Nature Machine Intelligence* | Mengkritisi bahaya penjelasan *post-hoc* pada model *black-box* untuk keputusan berdampak tinggi dan merekomendasikan model berbasis aturan yang transparan. | Memperkuat argumen etika, transparansi jejak aturan (*HOW* & *WHY-NOT trace*), dan penghindaran bias atribut `parents`. |
| 11 | **Russell & Norvig (2020)** — *Artificial Intelligence: A Modern Approach (4th ed.)* | Formalisasi *Knowledge-Based Agents*, logika proposisional/predikat, serta sifat *soundness* & *completeness* inferensi klausa pasti. | Menjadi acuan standar struktur agen logis, notasi formal *Knowledge Base*, dan penjaminan terminasi (*fixpoint*). |

---

## 3. Eksplorasi Alternatif & Pemilihan Metode Paling Efisien dan Efektif

Untuk menjawab pertanyaan ***"Bagaimana aturan diperoleh secara valid, serta metode apa yang paling efisien dan efektif untuk Topik 3?"***, proyek ini memadukan **Akuisisi Aturan Offline berbasis Decision Tree (Quinlan, 1987)** dengan **Mesin Inferensi Sistem Pakar Mandiri (Agenda-Driven Indexed Forward Chaining)** pada **4 dimensi rekayasa**:

### 3.1 Perbandingan Komprehensif Alternatif Metode

#### A. Dimensi Akuisisi Pengetahuan (*Knowledge Acquisition* — Menjawab Masukan Dosen)

| Pendekatan Akuisisi | Cara Kerja | Kelebihan & Kekurangan | Keputusan |
| :--- | :--- | :--- | :---: |
| **1. Pure Manual Authoring** (Intuisi Semata) | Aturan `IF–THEN` dan bobot *Salience* ditulis murni berdasarkan asumsi perancang. | Rawan bias subjektif, sulit menjawab justifikasi ilmiah mengapa suatu atribut diprioritaskan di atas atribut lain. | Ditinggalkan |
| **2. Direct Decision Tree Leaves Tanpa Refaktorisasi** | Mengonversi langsung setiap jalur *root-to-leaf* pohon menjadi aturan datar 1 lapis. | Meskipun objektif, aturan menjadi datar (tanpa *fakta antara* sehingga tidak ada *multi-step chaining*) dan jumlah daun mudah melampaui batas 15 aturan. | Kurang sesuai untuk CLO3 |
| **3. Decision Tree–Guided Extraction + Hierarchical Refactoring (Quinlan, 1987)** | Induksi **ID3 (Entropy & IG)** $\rightarrow$ identifikasi atribut dominan & ekuivalensi nilai menjadi **Lapis 1 (Fakta Antara)** $\rightarrow$ **Confidence Pruning ($\tau=70\%$)** & **Condition Dropping** menjadi **Lapis 2 (Keputusan)** dengan *Salience* berbasis *Purity*. | **Paling Valid & Efektif:** Setiap aturan punya dasar matematis (*IG, Support, Purity*), tetap memenuhi batas **15 aturan**, dan menjalankan **multi-step Forward Chaining**. | **METODE TERPILIH** |

#### B. Dimensi Struktur Basis Pengetahuan (*Knowledge Representation*)

| Pendekatan | Mekanisme | Kompleksitas / Cakupan pada 15 Aturan | Sesuai Tujuan Topik 3? | Keputusan |
| :--- | :--- | :--- | :--- | :---: |
| **Flat Conjunctive Rules** | `IF a1 AND a2 ... AND a8 THEN keputusan` langsung dari input ke output. | Hanya berjalan 1 langkah (mirip `if-else` biasa, tanpa *chaining* fakta antara). | Kurang menunjukkan esensi *chaining* CLO3. | Ditolak |
| **Hierarchical Predicate Rules (2-Layer Decomposition)** | Fakta input $\rightarrow$ **8 Aturan Fakta Antara** (`R1`–`R8`) $\rightarrow$ **7 Aturan Keputusan** (`R9`–`R15`). | Uji pada 12.960 data: cakupan **80,00% (10.368 data)**, zona ambigu terpangkas rapi **20,00% (`undecided`)**, kesesuaian label 4-kelas **90,22%**. | **Sangat sesuai** (rantai inferensi 2 langkah + transparan). | **DIPILIH** |

#### C. Dimensi Algoritme Mesin Inferensi (*Forward Chaining Engine* — Wajib Mandiri)

| Algoritme Forward Chaining | Cara Kerja | Kompleksitas Waktu per Kasus | Kelebihan & Kekurangan | Keputusan |
| :--- | :--- | :--- | :--- | :---: |
| **1. Naive Iterative Scan FC** | Setiap iterasi mengecek ulang seluruh aturan $R$ dan seluruh premis $P$ dari awal sampai tidak ada fakta baru. | $O(I \cdot R \cdot P)$, kasus terburuk **$O(R^2 \cdot P)$** | Mudah ditulis, namun boros evaluasi premis berulang saat diuji pada 12.960 baris data. | **Baseline Pembanding** |
| **2. Full Rete Network** (Forgy, 1982) | Graf *Alpha-Beta Join Nodes* penuh untuk variabel *First-Order Logic* kompleks. | $O(\Delta F)$ per perubahan fakta | *Over-engineered* untuk 15 aturan predikat *ground* dan menyulitkan keterbacaan *trace* akademik. | Tidak perlu versi penuh |
| **3. Agenda-Driven Indexed Forward Chaining** (*Dowling–Gallier + Alpha Fact Index*) | **Inverted Fact-to-Rule Index** + **Counter Klausul Belum Terpenuhi** + **Antrean Agenda Fakta**. Hanya aturan yang memuat fakta baru di agenda yang diperiksa. | **$O(N + K)$ Linear!** ($N$ = fakta, $K = \sum |premis|$ ukuran KB) | Waktu linear, nol pemeriksaan premis mubazir, mandiri 100%, dan *trace* per siklus presisi. | **METODE UTAMA TERPILIH** |

#### D. Dimensi Strategi Resolusi Konflik (*Conflict Resolution*)
- **Baseline:** *Rule Ordering (First-Match)* — bergantung pada urutan penulisan aturan di kode.
- **Metode Utama Terpilih:** **Hierarchical LEX-Salience (`Refractoriness` $\rightarrow$ `Salience berbasis Purity DT` $\rightarrow$ `Specificity` $\rightarrow$ `Recency`)**. Keunggulan pendekatan ini: prioritas aturan tidak ditentukan sembarangan, melainkan diturunkan langsung dari **tingkat kemurnian (*Purity*)** masing-masing aturan pada Decision Tree, sehingga aturan spesifik ber-purity tinggi (`R11`: Purity 93,40%) selalu mengalahkan aturan hasil generalisasi (*condition dropping*) yang lebih umum (`R14`).

#### E. Dimensi Pengayaan Inferensi (*Backward Chaining*)
- **Metode Pengayaan Terpilih:** **Goal-Driven Backward Chaining dengan *Memoization* (`proven_cache`) dan *Cycle Detection* (`active_goals`)** untuk verifikasi cepat satu hipotesis spesifik secara *lazy/short-circuit*.

---

## 4. Akuisisi Aturan via Decision Tree, Arsitektur, & Basis Pengetahuan (15 Aturan)

### 4.1 Proses Akuisisi Pengetahuan Berbasis Decision Tree (ID3 & Quinlan 1987)

Untuk membuktikan secara objektif dari mana aturan `R1`–`R15` berasal, dilakukan **induksi pohon keputusan ID3 (Entropy & Information Gain)** pada seluruh `12.960` baris `data/nursery.data` dengan 4 kelas target (`not_recom`, `spec_prior`, `priority`, `recommend`).

#### Langkah 1: Perhitungan Entropy & Information Gain (Validasi Pemilih Atribut)
- **Root Entropy ($N = 12.960$, 4 kelas):** $H(S) = 1,7151$ bit.
- **Sub-tree Entropy setelah `health != not_recom` ($N = 8.640$, 3 kelas):** $H(S_{\text{valid}}) = 1,1953$ bit.

| Atribut | IG Level 0 ($N=12.960$) | IG Sub-tree `health != not_recom` ($N=8.640$) | Peran di Pohon & Status Pemakaian |
| :--- | :---: | :---: | :--- |
| **`health`** | **0,9588** *(Tertinggi #1)* | **0,0607** *(Tertinggi #3 non-parents)* | **Root Split**: Memisahkan 100% `not_recom` (`IG=0,9588`), lalu membedakan `priority` vs `recommended`. |
| **`has_nurs`** | **0,1962** *(Tertinggi #2)* | **0,2944** *(Tertinggi #1)* | **Level-1 Split**: Pemisah utama kedaruratan pengasuhan di bawah `health=priority` (`IG=0,3602`) & `health=recommended` (`IG=0,2898`). |
| `parents` | 0,0728 | 0,1092 | Muncul di Tree A, **dikecualikan di Tree B (*Fairness-Aware*)** untuk mitigasi bias status orang tua. |
| **`social`** | **0,0222** | **0,0333** | **Level-2 Split** dominan di bawah `health=recommended` (`IG=0,1358–0,2050`). |
| **`housing`** | **0,0195** | **0,0293** | **Level-2 Split** di bawah `health=priority` (`IG=0,0215–0,0596`) dan Level-3 pemisah `recommend`. |
| `children` | 0,0117 | 0,0176 | IG kecil; tidak masuk 3 lapis teratas. |
| `form` | 0,0053 | 0,0080 | IG sangat kecil; muncul marjinal hanya di `very_crit`. |
| `finance` | 0,0042 | 0,0064 | **Level-3 Split** bersama `housing` untuk memisahkan cabang murni `recommend` (`convenient` & `convenient`). |

#### Langkah 2: Bukti Matematis Penggabungan Nilai Atribut (Fakta Antara)
Analisis distribusi kelas pada setiap cabang **Tree B (7 atribut tanpa `parents`)** membuktikan adanya **2 pasangan nilai atribut yang memiliki distribusi kelas 100% identik** di seluruh 8.640 baris `health != not_recom`:
1. **`has_nurs(proper)` $\equiv$ `has_nurs(less_proper)`:** Pada semua sub-pohon, keduanya menghasilkan jumlah dan komposisi kelas yang sama persis (contoh pada `health=priority`: masing-masing $N=864$ dengan distribusi identik; pada `health=recommended`: masing-masing `priority:222, recommend:66` saat `social != problematic` dan `priority:225, spec_prior:63` saat `social=problematic`). Keduanya digabung secara valid menjadi fakta antara **`kondisi_asuh(memadai)`** (`R5`).
2. **`social(nonprob)` $\equiv$ `social(slightly_prob)`:** Pada semua cabang `health=recommended`, keduanya menghasilkan distribusi kelas yang 100% identik (contoh pada `proper/less_proper`: masing-masing `priority:222, recommend:66`). Keduanya digabung menjadi fakta antara **`kondisi_sosial(stabil)`** (`R6`).

#### Langkah 3: Tiga Operasi Transformasi Quinlan (1987) Menuju 15 Aturan (`R1`–`R15`)
1. **Confidence-Threshold Pruning ($\tau = 70\%$):**  
   Cabang daun Tree B dengan kemurnian di bawah $\tau = 70\%$ tidak dijadikan aturan karena tidak cukup meyakinkan:
   - `health=priority` $\land$ `has_nurs=improper` (864 data, purity 56,25%–64,58%),
   - `health=recommended` $\land$ `has_nurs=improper` $\land$ `social != problematic` (576 data, purity 66,67%),
   - `health=recommended` $\land$ `has_nurs in {critical, very_crit}` $\land$ `social != problematic` (1.152 data, purity 56,25%–65,63%).  
   Total **2.592 instansi (20,00%)** otomatis jatuh ke status **`undecided`** (*human-in-the-loop*).  
   *(Pengecualian terjustifikasi: cabang `recommend` pada `housing=convenient` $\land$ `finance=convenient` dipertahankan sebagai `R15` meski purity tanpa `parents` adalah 66,67%—karena untuk `parents != great_pret` purity-nya mencapai **100,00%**, serta diperlukan agar keempat kelas output terwakili).*
2. **Hierarchical Sub-tree Refactoring (Lapis 1 `R1`–`R8`):**  
   Atribut split pohon dikelompokkan menjadi **8 aturan fakta antara** agar sistem pakar menjalankan *multi-step chaining* (bukan aturan datar 1 lapis).
3. **Condition Dropping / Generalisasi Aturan (Quinlan, 1987):**  
   Pada cabang `health=recommended` $\land$ `has_nurs in {proper, less_proper}` $\land$ `social=problematic`, syarat `kondisi_asuh(memadai)` digeneralisasikan (*dropped*) sehingga menghasilkan **`R14`**: `IF status_kesehatan(layak) AND social(problematic) THEN keputusan(priority)`. Dampaknya sesuai teori Quinlan (1987): aturan tidak lagi saling terpisah mutlak, sehingga memunculkan **576 kasus konflik nyata (4,44%)** antara aturan spesifik **`R11` (`spec_prior`, Purity 93,40%, Spec 3)** dan aturan umum **`R14` (`priority`, Spec 2)** yang dipecahkan oleh *Hierarchical Conflict Resolution*.

---

### 4.2 Arsitektur Lengkap Sistem Pakar Usulan

```mermaid
flowchart TD
    subgraph Offline_KA["0. Akuisisi Pengetahuan Offline (Quinlan, 1987)"]
        DT_DATA["Dataset UCI Nursery (12.960 Data)"] --> ID3["Induksi Decision Tree ID3 (Tree B: Fairness-Aware, Tanpa parents)"]
        ID3 --> PRUNE["Confidence Pruning (tau=70%), Sub-tree Refactoring, & Condition Dropping"]
        PRUNE --> KB["Knowledge Base Final: 15 Aturan R1-R15 + Salience berbasis Purity"]
    end

    subgraph Input_Layer["1. Lapisan Input & Encoding"]
        RAW["Data Kasus Uji / UCI Nursery (8 Atribut)"] --> AUDIT["Validator & Fact Encoder (Normalisasi nonprob & Notasi Predikat)"]
    end

    subgraph Core_Memory["2. Memori & Indeks Pengetahuan"]
        KB --> IDX["Alpha / Inverted Fact Index (Fakta -> Daftar Aturan Terkait)"]
        AUDIT --> WM["Working Memory (Fakta Awal + Timestamp Recency)"]
        AUDIT --> AG["Agenda Queue (Antrean Fakta Baru Belum Diproses)"]
    end

    subgraph Engine_Layer["3. Mesin Inferensi Ganda (Mandiri)"]
        AG --> AFC["Agenda-Driven Indexed Forward Chaining - O(N+K) Linear"]
        IDX --> AFC
        WM <--> AFC
        AFC --> CS["Conflict Set (Aturan yang Semua Klausulnya Terpenuhi)"]
        CS --> CR["Hierarchical Conflict Resolver (Refractoriness -> Salience Purity -> Specificity -> Recency)"]
        CR --> FIRE["Rule Firing (Tambah Fakta Baru ke WM & Agenda)"]
        FIRE --> AG

        GOAL["Query Hipotesis Spesifik (Opsional)"] --> BC["Memoized Backward Chaining (Goal-Driven + Cycle Guard)"]
        KB --> BC
        WM --> BC
    end

    subgraph Explain_Layer["4. Dual-Mode Explanation & Evaluasi"]
        FIRE --> TR["HOW Tracer (Jejak Iterasi, Fakta Antara, & Log Konflik)"]
        CR --> TR
        AFC --> WN["WHY-NOT Diagnostics (Analisis Near-Miss Premis saat Undecided)"]
        BC --> TR
        TR --> OUT["Keputusan Akhir (4 Kelas / undecided) + Penjelasan Naratif"]
        WN --> OUT
    end
```
*Gambar 4. Arsitektur lengkap yang menggabungkan akuisisi aturan offline berbasis Decision Tree (Quinlan, 1987) dengan mesin inferensi Forward Chaining terindeks.*

---

### 4.3 Basis Pengetahuan Final (Tepat 15 Aturan: `R1`–`R15`)

```mermaid
flowchart LR
    subgraph Input_Facts["Fakta Input (Atribut Utama dari Tree B)"]
        F_H["health(...)"]
        F_HN["has_nurs(...)"]
        F_SO["social(...)"]
        F_HO["housing(...)"]
        F_FI["finance(...)"]
    end

    subgraph Layer1["Lapis 1: 8 Aturan Fakta Antara (R1-R8)"]
        I_SK1["status_kesehatan(ditolak) [R1]"]
        I_SK2["status_kesehatan(prioritas_medis) [R2]"]
        I_SK3["status_kesehatan(layak) [R3]"]
        I_KA1["kondisi_asuh(darurat) [R4]"]
        I_KA2["kondisi_asuh(memadai) [R5]"]
        I_KS["kondisi_sosial(stabil) [R6]"]
        I_KE1["kondisi_ekonomi(stabil) [R7]"]
        I_KE2["kondisi_ekonomi(tertekan) [R8]"]
    end

    subgraph Layer2["Lapis 2: 7 Aturan Keputusan (R9-R15)"]
        D_NR["keputusan(not_recom) [R9 | Purity 100%]"]
        D_SP["keputusan(spec_prior) [R10, R11 | Purity 93,40%]"]
        D_PR["keputusan(priority) [R12, R13, R14 | Purity 78,13%-85,83%]"]
        D_RC["keputusan(recommend) [R15 | Purity 66,67%]"]
    end

    F_H --> I_SK1 & I_SK2 & I_SK3
    F_HN --> I_KA1 & I_KA2
    F_SO --> I_KS
    F_HO & F_FI --> I_KE1 & I_KE2

    I_SK1 --> D_NR
    I_SK2 & I_KA1 --> D_SP
    I_SK3 & I_KA1 & F_SO --> D_SP
    I_SK3 & I_KA2 & I_KS & I_KE2 --> D_PR
    I_SK2 & I_KA2 --> D_PR
    I_SK3 & F_SO --> D_PR
    I_SK3 & I_KA2 & I_KS & I_KE1 --> D_RC
```
*Gambar 5. Graf ketergantungan aturan (Rule Dependency Graph) hasil ekstraksi dan refaktorisasi Decision Tree Tree B (`R1`–`R15`).*

#### Tabel Spesifikasi Lengkap 15 Aturan IF–THEN (*Knowledge Base*)

| ID | Lapis | Aturan Logika (`IF <Premis> THEN <Konklusi>`) | Dasar Decision Tree (IG / Support / Purity) | Salience | Specificity |
| :---: | :---: | :--- | :--- | :---: | :---: |
| **R1** | L1 | `IF health(not_recom) THEN status_kesehatan(ditolak)` | Root Split (`IG = 0,9588`, $N=4.320$) | 100 | 1 |
| **R2** | L1 | `IF health(priority) THEN status_kesehatan(prioritas_medis)` | Root Split (`IG = 0,9588`, $N=4.320$) | 85 | 1 |
| **R3** | L1 | `IF health(recommended) THEN status_kesehatan(layak)` | Root Split (`IG = 0,9588`, $N=4.320$) | 80 | 1 |
| **R4** | L1 | `IF (has_nurs(critical) OR has_nurs(very_crit)) THEN kondisi_asuh(darurat)` | Level-1 Split (`IG = 0,2898–0,3602`) | 85 | 1 |
| **R5** | L1 | `IF (has_nurs(proper) OR has_nurs(less_proper)) THEN kondisi_asuh(memadai)` | Level-1 Split (Ekuivalensi distribusi 100%) | 75 | 1 |
| **R6** | L1 | `IF (social(nonprob) OR social(slightly_prob)) THEN kondisi_sosial(stabil)` | Level-2 Split (`IG = 0,1358–0,2050`, Ekuivalensi 100%) | 75 | 1 |
| **R7** | L1 | `IF housing(convenient) AND finance(convenient) THEN kondisi_ekonomi(stabil)` | Level-3 Split pemisah cabang `recommend` | 70 | 2 |
| **R8** | L1 | `IF (housing(less_conv) OR housing(critical) OR finance(inconv)) THEN kondisi_ekonomi(tertekan)` | Komplemen `R7` untuk cabang `priority` | 70 | 1 |
| **R9** | L2 | `IF status_kesehatan(ditolak) THEN keputusan(not_recom)` | Support **4.320** · Purity **100,00%** | **100** | 1 |
| **R10** | L2 | `IF status_kesehatan(prioritas_medis) AND kondisi_asuh(darurat) THEN keputusan(spec_prior)` | Support **1.728** · Purity **93,40%** | **95** | 2 |
| **R11** | L2 | `IF status_kesehatan(layak) AND kondisi_asuh(darurat) AND social(problematic) THEN keputusan(spec_prior)` | Support **576** · Purity **93,40%** | **93** | 3 |
| **R12** | L2 | `IF status_kesehatan(layak) AND kondisi_asuh(memadai) AND kondisi_sosial(stabil) AND kondisi_ekonomi(tertekan) THEN keputusan(priority)` | Support **960** · Purity **85,83%** | **86** | 4 |
| **R13** | L2 | `IF status_kesehatan(prioritas_medis) AND kondisi_asuh(memadai) THEN keputusan(priority)` | Support **1.728** · Purity **78,13%** | **80** | 2 |
| **R14** | L2 | `IF status_kesehatan(layak) AND social(problematic) THEN keputusan(priority)` | Generalisasi (*condition dropping*, Quinlan 1987) dari cabang `memadai` (Support **576**, Purity **78,13%**); raw match **1.440** (864 non-konflik + 576 konflik dengan `R11`) | **78** | 2 |
| **R15** | L2 | `IF status_kesehatan(layak) AND kondisi_asuh(memadai) AND kondisi_sosial(stabil) AND kondisi_ekonomi(stabil) THEN keputusan(recommend)` | Support **192** · Purity **66,67%** tanpa `parents` (**100,00%** untuk `parents != great_pret`) | **70** | 4 |

#### Verifikasi Empiris Kinerja Desain 15 Aturan pada 12.960 Data UCI Nursery
Hasil simulasi langsung terhadap seluruh 12.960 instansi `data/nursery.data` menunjukkan:
- **Total Cakupan Aturan (*Rule Coverage*):** **10.368 dari 12.960 instansi (80,00%)**.
- **Distribusi Keputusan Akhir (dengan Resolusi Konflik *Salience berbasis Purity + Specificity*):**
  - `not_recom`: **4.320 instansi (33,33%)**
  - `priority`: **3.552 instansi (27,41%)**
  - `spec_prior`: **2.304 instansi (17,78%)**
  - `recommend`: **192 instansi (1,48%)**
- **Kasus Konflik Keputusan yang Terdeteksi & Terselesaikan:** **576 instansi (4,44%)** — seluruhnya terjadi akibat generalisasi `R14` (*condition dropping*) yang berkonflik dengan aturan spesifik `R11` (`spec_prior`), dan terselesaikan konsisten ke `spec_prior` karena `R11` memiliki *Salience* (93 vs 78) dan *Specificity* (3 vs 2) lebih tinggi.
- **Kasus `undecided` (Cabang Terpangkas $\tau = 70\%$):** **2.592 instansi (20,00%)** — merupakan kombinasi ber-purity rendah (misalnya `has_nurs(improper)` atau `health(recommended)` + `kondisi_asuh(darurat)` + `kondisi_sosial(stabil)`).
- **Kesesuaian Deskriptif terhadap Label 4-Kelas Dataset pada Data Tercakup:** **9.354 / 10.368 (90,22%)** tanpa menggunakan atribut bias `parents`. *(Angka ini disajikan sebagai analisis kesesuaian deskriptif, bukan validasi kebijakan resmi).*

---

### 4.4 Detail Mekanisme Efisiensi Mesin Inferensi

#### A. *Naive Forward Chaining* vs *Agenda-Driven Indexed Forward Chaining*
Pada **Agenda-Driven Indexed Forward Chaining**:
1. Saat inisialisasi *Knowledge Base*, sistem membangun kamus terbalik `fact_index[fakta] -> [(rule_id, clause_idx), ...]`.
2. Setiap aturan $r$ memiliki penghitung `unsatisfied_count[r]` = banyaknya klausa konjungtif pada premis $r$.
3. Setiap fakta awal dimasukkan ke *Working Memory* (dengan `timestamp`) dan `agenda_queue`.
4. Selama `agenda_queue` atau `conflict_set` belum kosong:
   - Ambil fakta baru $f$ dari `agenda_queue`; hanya kunjungi `(rule_id, clause_idx)` yang terdaftar di `fact_index[f]`, tandai klausa terpenuhi, lalu kurangi `unsatisfied_count[rule_id]` sebesar 1.
   - Begitu `unsatisfied_count[rule_id] == 0` dan aturan belum pernah dipicu (*Refractoriness*), masukkan ke **Conflict Set**.
   - Pilih **1 aturan terbaik** melalui **Conflict Resolver**, eksekusi konklusinya ke *Working Memory* & `agenda_queue`, catat pada *Inference Trace*, lalu ulangi hingga mencapai *fixpoint*.

```mermaid
flowchart TD
    subgraph Naive_FC["A. Naive Iterative Forward Chaining - O(R^2 * P)"]
        N1["Iterasi i: Mulai dari Aturan R1 s.d. R15"] --> N2["Cek ulang semua premis tiap aturan ke Working Memory"]
        N2 --> N3{"Ada aturan baru terpicu?"}
        N3 -- "Ya (Ulang pindai semua R1-R15 lagi!)" --> N1
        N3 -- "Tidak" --> N4["Selesai (Banyak pengecekan premis berulang)"]
    end

    subgraph Indexed_FC["B. Agenda-Driven Indexed Forward Chaining - O(N+K) Linear"]
        I1["Pre-compute sekali: Inverted Fact Index + Counter Klausul"] --> I2["Pop Fakta Baru f dari Agenda Queue"]
        I2 --> I3["Lookup O(1): Hanya cek aturan yang memuat f di Fact Index"]
        I3 --> I4["Kurangi unsatisfied_count aturan terkait"]
        I4 --> I5{"unsatisfied_count == 0 & belum fired?"}
        I5 -- "Ya" --> I6["Masukkan ke Conflict Set"]
        I5 -- "Tidak" --> I7{"Agenda / Conflict Set masih ada?"}
        I6 --> I8["Conflict Resolver pilih 1 aturan terbaik -> Tambah fakta baru ke WM & Agenda"]
        I8 --> I7
        I7 -- "Ya" --> I2
        I7 -- "Tidak" --> I9["Fixpoint Tercapai (Nol pengecekan premis mubazir!)"]
    end
```
*Gambar 6. Perbandingan mekanisme Naive Forward Chaining vs Agenda-Driven Indexed Forward Chaining.*

#### B. Hierarki Strategi Resolusi Konflik
```mermaid
flowchart TD
    CS["Conflict Set: Kandidat Aturan Siap Dipicu {Ra, Rb, ...}"] --> REF["1. Filter Refractoriness: Buang aturan yang sudah pernah dipicu"]
    REF --> SAL{"2. Bandingkan Salience (Berbasis Purity Decision Tree)"}
    SAL -- "Ada nilai tertinggi tunggal" --> WIN["Pilih Aturan Pemenang"]
    SAL -- "Seri (Tie)" --> SPEC{"3. Bandingkan Specificity (Jumlah Kondisi AND)"}
    SPEC -- "Ada yang lebih spesifik" --> WIN
    SPEC -- "Seri (Tie)" --> REC{"4. Bandingkan Recency (Timestamp Fakta Premis Terbaru - Prinsip LEX)"}
    REC -- "Ada fakta lebih baru" --> WIN
    REC -- "Seri (Tie)" --> ORD["5. Tie-Breaker Akhir: Urutan Definisi Aturan (R_id terkecil)"]
    ORD --> WIN

    WIN --> EXEC["Eksekusi Konklusi & Rekam ke Inference Trace"]
    EXEC --> CHECK_DEC{"Apakah terdapat kandidat keputusan(X) vs keputusan(Y) (X != Y)?"}
    CHECK_DEC -- "Ya" --> LOG_CONF["Catat ke Conflict Log: Aturan yang kalah, alasan (Salience/Specificity), & keputusan pemenang"]
    CHECK_DEC -- "Tidak" --> NEXT["Lanjut Siklus Berikutnya"]
    LOG_CONF --> NEXT
```
*Gambar 7. Pohon keputusan Hierarchical Conflict Resolution dengan Salience berbasis Purity Decision Tree.*

#### C. Pengayaan: *Memoized Goal-Driven Backward Chaining*
```mermaid
sequenceDiagram
    autonumber
    participant U as Evaluator / Pengguna
    participant BC as Backward Chaining Engine
    participant Cache as Memoization & Cycle Guard
    participant KB as Knowledge Base (Goal Index)
    participant WM as Working Memory (Fakta Awal)

    U->>BC: prove(goal = "keputusan(spec_prior)")
    BC->>Cache: Cek goal di WM / proven_cache / active_goals?
    Cache-->>BC: Belum ada (Tandai active_goals += keputusan(spec_prior))
    BC->>KB: Ambil aturan ber-konklusi keputusan(spec_prior) (Urut Salience: R10, R11)
    KB-->>BC: Kandidat [R10, R11]

    Note over BC,WM: Uji cabang R10: status_kesehatan(prioritas_medis) AND kondisi_asuh(darurat)
    BC->>BC: Sub-goal 1: prove("status_kesehatan(prioritas_medis)") via R2
    BC->>WM: Cek fakta dasar "health(priority)"
    WM-->>BC: False (Misal pendaftar memiliki health(recommended))
    Note over BC: Short-circuit evaluasi R10! Pindah ke R11!

    Note over BC,WM: Uji cabang R11: status_kesehatan(layak) AND kondisi_asuh(darurat) AND social(problematic)
    BC->>WM: Sub-goal 1 via R3 -> cek "health(recommended)" (True)
    BC->>WM: Sub-goal 2 via R4 -> cek "has_nurs(critical/very_crit)" (True)
    BC->>WM: Sub-goal 3 -> cek langsung fakta "social(problematic)" (True)
    BC->>Cache: Simpan "keputusan(spec_prior)" = True beserta Proof Tree
    BC-->>U: Hasil: TERBUKTI (True) + Pohon Bukti [R3, R4 -> R11]
```
*Gambar 8. Alur pengayaan Backward Chaining dengan short-circuit evaluation, memoization, dan cycle guard.*

---

## 5. Rancangan Kasus Uji (*Test Cases*), Eksperimen Pembanding, dan Evaluasi

### 5.1 Rancangan 7 Kasus Uji Terstruktur (Melebihi Minimal 5 Kasus Wajib)

| Kode | Kategori Skenario Uji | Fakta Input Kasus | Jejak Aturan yang Diharapkan (*Expected Trace*) | Keputusan Akhir | Tujuan Pengujian Utama |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **TC-01** | Normal — Rekomendasi Reguler | `usual, proper, complete, 1, convenient, convenient, nonprob, recommended` | `R3` $\rightarrow$ `R5` $\rightarrow$ `R6` $\rightarrow$ `R7` $\rightarrow$ **`R15`** | `recommend` | Memvalidasi inferensi 2 lapis pada cabang stabil (`housing=convenient`, `finance=convenient`). |
| **TC-02** | Prioritas Reguler via Ekonomi Tertekan | `usual, proper, complete, 2, critical, inconv, nonprob, recommended` | `R3` $\rightarrow$ `R5` $\rightarrow$ `R6` $\rightarrow$ `R8` $\rightarrow$ **`R12`** | `priority` | Memvalidasi pengaruh split ekonomi (`R8`: `housing=critical`, `finance=inconv`) menuju `priority`. |
| **TC-03** | Darurat Asuh & Medis — Prioritas Khusus | `pretentious, very_crit, complete, 2, convenient, convenient, nonprob, priority` | `R2` $\rightarrow$ `R4` $\rightarrow$ `R6` $\rightarrow$ `R7` $\rightarrow$ **`R10`** | `spec_prior` | Memvalidasi aturan ber-purity tinggi `R10` (93,40%) pada darurat medis & pengasuhan. |
| **TC-04** | Veto Kelayakan Kesehatan | `great_pret, very_crit, foster, more, critical, inconv, problematic, not_recom` | `R1` $\rightarrow$ `R4` $\rightarrow$ `R8` $\rightarrow$ **`R9`** | `not_recom` | Menguji bahwa veto kesehatan `R9` (Purity 100%, Salience 100) memutus kelayakan meski faktor lain darurat. |
| **TC-05** | **Konflik Aturan (`R11` vs `R14` akibat *Condition Dropping*)** | `usual, critical, complete, 2, convenient, convenient, problematic, recommended` | Lapis 1: `R3`, `R4`, `R7`. **Conflict Set Keputusan:** `R11` (`spec_prior`, Sal=93, Spec=3) **berkonflik dengan** `R14` (`priority`, Sal=78, Spec=2). | `spec_prior` *(Hierarchical)* vs `priority` *(Naive Order jika `R14` di atas)* | Membuktikan deteksi konflik nyata hasil generalisasi Quinlan dan keunggulan *Salience berbasis Purity + Specificity*. |
| **TC-06** | **Aturan Tidak Terpenuhi / Cabang Terpangkas ($\tau = 70\%$)** | `usual, improper, complete, 1, convenient, convenient, nonprob, recommended` | `R3`, `R6`, `R7` terpicu, namun `has_nurs(improper)` membuat **`R4` & `R5` tidak terpenuhi**, sehingga Lapis 2 gagal dipicu. | **`undecided`** | Menguji pemangkasan cabang ambigu (`improper`, purity 66,67%) & *WHY-NOT Diagnostics* (`R15` kurang `kondisi_asuh(memadai)`). |
| **TC-07** | **Fakta Input Tidak Lengkap (*Incomplete Evidence*)** | Hanya diketahui: `housing(critical)`, `finance(inconv)`, `social(problematic)` *(atribut `health` & `has_nurs` kosong)* | `R8` (`kondisi_ekonomi(tertekan)`) terpicu, tetapi Lapis 2 gagal karena `status_kesehatan(...)` belum diketahui. | **`undecided`** | Menguji ketahanan sistem terhadap data parsial & kemampuan menjelaskan atribut yang masih dibutuhkan. |

---

### 5.2 Rancangan Eksperimen Pembanding (Kewajiban Poin 3d Ketentuan Umum)

1. **Eksperimen 1 — Efisiensi Mesin Inferensi (*Naive Iterative FC* vs *Agenda-Driven Indexed FC*):**
   - **Objek Uji:** Eksekusi seluruh **12.960 instansi** UCI Nursery.
   - **Metrik:** Total pemeriksaan klausul premis (*premise evaluations*), jumlah iterasi, *wall-clock time* (ms), serta verifikasi kesamaan output 100%.
2. **Eksperimen 2 — Konsistensi Strategi Resolusi Konflik (*Rule Ordering* vs *Specificity-Only* vs *Hierarchical Salience berbasis Purity + Specificity + Recency*):**
   - **Objek Uji:** **576 instansi berkonflik** (`R11` vs `R14`) + *order sensitivity test* (pengacakan urutan aturan Lapis 2).
   - **Metrik:** Jumlah pergeseran keputusan (`spec_prior` terdegradasi ke `priority`) dan *Order-Invariance Score*.
3. **Eksperimen 3 — Validasi Akuisisi Aturan Decision Tree & Perbandingan *Threshold Pruning* ($\tau$):**
   - **Objek Uji:** Membandingkan Tree A (8 atribut dengan `parents`) vs Tree B (7 atribut *fairness-aware*), serta variasi ambang pemangkasan $\tau \in \{60\%, 70\%, 80\%\}$ terhadap *Rule Coverage* vs *Descriptive Label Agreement* pada 12.960 data.
4. **Eksperimen 4 (Pengayaan) — *Forward Chaining* vs *Memoized Backward Chaining*:**
   - **Objek Uji:** Query tunggal `keputusan(spec_prior)?` dan `keputusan(not_recom)?` pada `TC-01` s.d. `TC-07`.
   - **Metrik:** Jumlah aturan dan fakta dasar yang diperiksa.

---

### 5.3 Rencana Metrik Evaluasi & Kerangka Analisis Keterbatasan

| Dimensi Evaluasi | Metrik / Indikator Kuantitatif & Kualitatif | Target / Fokus Analisis |
| :--- | :--- | :--- |
| **1. Kebenaran Inferensi** | Kesesuaian terhadap 7 *test cases* (`TC-01`–`TC-07`) & verifikasi manual jejak logika. | **100% valid** secara deduktif (*soundness* terhadap *Knowledge Base*). |
| **2. Validitas Akuisisi & Cakupan** | *Purity* & *Support* aturan dari Decision Tree ID3, $\text{Coverage} = \frac{10.368}{12.960} = \mathbf{80,00\%}$, `undecided` = **20,00%**, dan *Descriptive Agreement* (**90,22%**). | Menjustifikasi setiap aturan secara kuantitatif via *IG* & *Purity*, tanpa mengklaim validasi kebijakan asli. |
| **3. Konsistensi Keputusan** | *Order-Invariance Score* saat urutan penulisan aturan diacak pada 576 kasus konflik (`R11` vs `R14`). | *Hierarchical Conflict Resolver* harus **100% order-invariant**. |
| **4. Kemampuan Penjelasan (*Explainability*)** | Kelengkapan *HOW Trace* (iterasi, aturan, fakta antara, konflik) & *WHY-NOT Diagnostics* (*missing premises*). | Setiap kasus uji memiliki tabel jejak langkah demi langkah dan penjelasan bahasa alami. |
| **5. Analisis Keterbatasan** | Evaluasi *trade-off* pemangkasan $\tau=70\%$, *brittleness* batas diskrit, dan hilangnya sebagian akurasi (`9,78%`) akibat penghapusan atribut `parents` demi keadilan (*fairness*). | Membahas *fairness–accuracy trade-off* serta keterbatasan logika deterministik terhadap ketidakpastian probabilistik. |

---

## 6. Daftar Pustaka

1. Bohanec, M., & Rajkovič, V. (1990). DEX: An expert system shell for decision support. *Sistemica*, 1(1), 145–157.
2. Bohanec, M., & Zupan, B. (1997). *Nursery* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5P88W (https://archive.ics.uci.edu/dataset/76/nursery)
3. Dowling, W. F., & Gallier, J. H. (1984). Linear-time algorithms for testing the satisfiability of propositional Horn formulae. *The Journal of Logic Programming*, 1(3), 267–284. https://doi.org/10.1016/0743-1066(84)90014-1
4. Forgy, C. L. (1982). Rete: A fast algorithm for the many pattern/many object pattern match problem. *Artificial Intelligence*, 19(1), 17–37. https://doi.org/10.1016/0004-3702(82)90020-0
5. Giarratano, J. C., & Riley, G. D. (2005). *Expert systems: Principles and programming* (4th ed.). Thomson Course Technology.
6. Negnevitsky, M. (2011). *Artificial intelligence: A guide to intelligent systems* (3rd ed.). Pearson Education Limited.
7. Olave, M., Rajkovič, V., & Bohanec, M. (1989). An application for admission in public school systems. In I. Th. M. Snellen, W. B. H. J. van de Donk, & J.-P. Baquiast (Eds.), *Expert systems in public administration* (pp. 145–160). Elsevier Science Publishers (North-Holland).
8. Quinlan, J. R. (1987). Generating production rules from decision trees. In *Proceedings of the 10th International Joint Conference on Artificial Intelligence (IJCAI-87)* (pp. 304–307). Morgan Kaufmann.
9. Quinlan, J. R. (1993). *C4.5: Programs for machine learning*. Morgan Kaufmann.
10. Rudin, C. (2019). Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead. *Nature Machine Intelligence*, 1(5), 206–215. https://doi.org/10.1038/s42256-019-0048-x
11. Russell, S., & Norvig, P. (2020). *Artificial intelligence: A modern approach* (4th ed.). Pearson.
12. Zupan, B., Bohanec, M., Bratko, I., & Demšar, J. (1997). Machine learning by function decomposition. In *Proceedings of the Fourteenth International Conference on Machine Learning (ICML '97)* (pp. 421–429). Morgan Kaufmann.
