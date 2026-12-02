# Progress Report: Problem Understanding, Kajian Literatur, dan Rancangan Metode Optimal
## Proyek Akhir Kecerdasan Buatan (KOM1327) — Topik 3: Sistem Pakar Berbasis Aturan dan Inferensi Logis

> **Program Studi Ilmu Komputer — IPB University**  
> **Tahun Akademik:** 2026/2027  
> **Topik:** Topik 3 — Sistem Pakar Berbasis Aturan dan Inferensi Logis (*CLO3 & CLO6*)  
> **Kelompok:** *(Isi Nomor Kelompok & Nama/NIM 4 Anggota)*  
> **Fokus Dokumen:** Pemahaman Masalah Mendalam (*Problem Understanding* & Audit Empiris Dataset), Sintesis Literatur Ilmiah, Pemilihan Metode Paling Efisien & Efektif, serta Rancangan Basis Pengetahuan & Eksperimen.

---

## Daftar Isi
1. [Bagian 1: Problem Understanding (Pemahaman Masalah & Audit Data)](#1-problem-understanding-pemahaman-masalah--audit-data)
2. [Bagian 2: Kajian Literatur Pendukung](#2-kajian-literatur-pendukung)
3. [Bagian 3: Eksplorasi Alternatif & Pemilihan Metode Paling Efisien dan Efektif](#3-eksplorasi-alternatif--pemilihan-metode-paling-efisien-dan-efektif)
4. [Bagian 4: Rancangan Detail Arsitektur, Basis Pengetahuan (15 Aturan), dan Algoritme](#4-rancangan-detail-arsitektur-basis-pengetahuan-15-aturan-dan-algoritme)
5. [Bagian 5: Rancangan Kasus Uji (*Test Cases*), Eksperimen Pembanding, dan Evaluasi](#5-rancangan-kasus-uji-test-cases-eksperimen-pembanding-dan-evaluasi)
6. [Daftar Pustaka](#6-daftar-pustaka)

---

## 1. Problem Understanding (Pemahaman Masalah & Audit Data)

### 1.1 Latar Belakang Masalah & Konteks Domain
Lembaga pendidikan anak usia dini (*nursery school*) maupun layanan pendidikan publik sering menghadapi masalah kelebihan pendaftar (*excessive enrollment*) dibanding daya tampung yang tersedia. Dalam situasi keterbatasan kuota, panitia penerimaan harus menentukan **tingkat rekomendasi atau prioritas penerimaan** berdasarkan berbagai faktor kondisi anak dan keluarga secara adil, konsisten, dan dapat dipertanggungjawabkan.

Studi kasus proyek ini menggunakan atribut dan instansi dari **UCI Nursery Dataset** (Bohanec & Zupan, 1997). Berdasarkan dokumentasi resmi dataset (`nursery.names`) dan publikasi aslinya (Olave et al., 1989; Bohanec & Rajkovič, 1990), dataset ini diturunkan dari sistem pendukung keputusan berbasis aturan **DEX (*Decision EXpert*)** yang dirancang bersama **13 pakar domain** di Ljubljana, Slovenia pada tahun 1980-an. Tantangan utama saat itu bukan sekadar mengurutkan pendaftar, melainkan **memberikan penjelasan objektif (*objective explanation*) kepada keluarga yang pendaftarannya ditolak atau ditunda**.

Dalam perspektif Kecerdasan Buatan modern, kasus seleksi pendidikan termasuk ke dalam kategori **keputusan berdampak tinggi (*high-stakes decision-making*)**. Penggunaan model *black-box* murni (seperti jaringan saraf dalam tanpa penjelasan eksplisit) menyulitkan audit keadilan dan hak sanggah (*contestability*) bagi pendaftar. Sebagaimana ditekankan oleh Rudin (2019), domain berisiko tinggi menuntut model yang **secara inheren dapat diinterpretasi (*inherently interpretable*)**, salah satunya melalui **Sistem Pakar Berbasis Aturan (*Rule-Based Expert System*)** yang setiap langkah penalarannya dapat ditelusuri (*traceable*).

```mermaid
flowchart LR
    subgraph Masalah_Nyata["Konteks Masalah Domain"]
        P1["Keterbatasan Kuota Pendidikan vs Banyaknya Pendaftar"]
        P2["Multi-Kriteria Keluarga, Ekonomi, Pengasuhan, Sosial, Kesehatan"]
        P3["Tuntutan Konsistensi & Transparansi Alasan Keputusan"]
    end

    subgraph Solusi_AI["Pendekatan AI Topik 3 (CLO3 & CLO6)"]
        S1["Representasi Fakta & 10-15 Aturan Logika IF-THEN"]
        S2["Mesin Inferensi Mandiri (Indexed Forward Chaining + Conflict Resolution)"]
        S3["Fasilitas Penjelasan (HOW Trace & WHY-NOT Diagnostics)"]
    end

    subgraph Luaran["Output Sistem"]
        O1["Keputusan Prioritas (not_recom / spec_prior / priority / recommend / undecided)"]
        O2["Jejak Inferensi Multi-Langkah & Deteksi Konflik"]
    end

    P1 --> S1
    P2 --> S1
    P3 --> S3
    S1 --> S2
    S2 --> S3
    S2 --> O1
    S3 --> O2
```
*Gambar 1. Pemetaan permasalahan domain menuju solusi Sistem Pakar Berbasis Aturan dan Inferensi Logis.*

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
| 1 | `parents` | 3 | `usual`, `pretentious`, `great_pret` | Kondisi tuntutan/situasi pekerjaan orang tua | `parents(usual)` |
| 2 | `has_nurs` | 5 | `proper`, `less_proper`, `improper`, `critical`, `very_crit` | Kelayakan pengasuhan anak saat ini di rumah/tempat lain | `has_nurs(very_crit)` |
| 3 | `form` | 4 | `complete`, `completed`, `incomplete`, `foster` | Kelengkapan struktur keluarga / pengasuhan wali | `form(foster)` |
| 4 | `children` | 4 | `1`, `2`, `3`, `more` | Jumlah tanggungan anak dalam keluarga | `children(more)` |
| 5 | `housing` | 3 | `convenient`, `less_conv`, `critical` | Kelayakan kondisi hunian tempat tinggal | `housing(critical)` |
| 6 | `finance` | 2 | `convenient`, `inconv` | Kestabilan kemampuan finansial keluarga | `finance(inconv)` |
| 7 | `social` | 3 | `nonprob`, `slightly_prob`, `problematic` | Kondisi dinamika/masalah sosial keluarga | `social(problematic)` |
| 8 | `health` | 3 | `recommended`, `priority`, `not_recom` | Rekomendasi medis/kesehatan anak untuk masuk sekolah | `health(priority)` |

#### B. Justifikasi Penyederhanaan Klasifikasi Output (Tugas Wajib 1)
Sesuai tugas wajib pertama (*"Tetapkan klasifikasi rekomendasi/prioritas pada skenario pendidikan yang disederhanakan"*), hasil audit data menunjukkan bahwa kelas `recommend` pada dataset asli hanya berjumlah **2 baris (0,015%)** dan `very_recom` berjumlah **328 baris (2,53%)**. Mempertahankan pemisahan keduanya dalam basis aturan kecil (10–15 aturan) tidak efisien dan tidak bermakna secara praktis.

Oleh karena itu, ditetapkan **4 kelas keputusan utama** ditambah **1 status diagnostik eksplisit**:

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
        P2["keputusan(spec_prior): Prioritas Khusus (Darurat Pengasuhan & Kerentanan Tinggi)"]
        P3["keputusan(priority): Prioritas Reguler (Butuh Dukungan Asuh / Sosial-Ekonomi)"]
        P4["keputusan(recommend): Rekomendasi Reguler (Layak & Kondisi Keluarga Stabil)"]
        P5["status(undecided): Kasus Abu-Abu / Di Luar Cakupan 15 Aturan (Perlu Review Manusia)"]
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
1. **Mitigasi Bias Sosial-Pekerjaan (`parents`):**
   Pada dataset asli era 1980-an, atribut `parents` memiliki kategori `usual`, `pretentious`, dan `great_pret` yang sangat memengaruhi peluang `spec_prior`. Dalam etika pendidikan kontemporer, memprioritaskan akses pendidikan anak berdasarkan label subjektif status/prestise orang tua berisiko melanggar prinsip **keadilan (*fairness*) dan non-diskriminasi**. Oleh sebab itu, prototipe akademik kami **secara sadar memfokuskan aturan pada indikator kesejahteraan objektif anak**: kelayakan kesehatan (`health`), kedaruratan pengasuhan (`has_nurs`), serta kerentanan ekonomi-sosial keluarga (`finance`, `housing`, `social`, `form`, `children`).
2. **Kejujuran Epistemik melalui Status `undecided` (*Human-in-the-Loop*):**
   Dengan batasan 10–15 aturan pada 12.960 kemungkinan kombinasi, memaksakan aturan *catch-all* (`ELSE recommend`) justru berbahaya secara etis karena menyembunyikan ketidaktahuan sistem. Mengembalikan status **`undecided`** secara eksplisit memastikan kasus batas (*borderline cases*) diserahkan kepada peninjau manusia (*human-in-the-loop*).
3. **Batas Validitas Prototipe Akademik:**
   Aturan yang dirancang bukan kebijakan resmi pemerintah/sekolah dan tidak boleh digunakan untuk seleksi peserta didik nyata. Perbandingan output dengan label UCI Nursery hanya digunakan untuk memetakan perilaku cakupan aturan, bukan memvalidasi kebijakan asli.

---

## 2. Kajian Literatur Pendukung

Berikut adalah sintesis literatur ilmiah yang menjadi landasan teoretis pemilihan representasi pengetahuan, efisiensi mesin inferensi, strategi resolusi konflik, dan etika sistem:

| No | Literatur Utama | Kontribusi Konsep / Algoritme | Implikasi pada Desain Proyek Topik 3 |
| :---: | :--- | :--- | :--- |
| 1 | **Forgy (1982)** — *Artificial Intelligence* | Memperkenalkan algoritme **Rete** dan pengindeksan memori alfa (*Alpha-Memory / Fact-to-Rule Indexing*) untuk menghindari pencocokan ulang seluruh aturan di setiap siklus. | Menginspirasi penggunaan **Inverted Fact Index** pada mesin *Forward Chaining* mandiri agar pencarian aturan yang relevan tidak perlu memindai seluruh aturan dari nol setiap iterasi. |
| 2 | **Dowling & Gallier (1984)** — *J. Logic Programming* | Membuktikan bahwa pengujian keterpenuhan dan *forward chaining* pada klausa Horn proposisional dapat diselesaikan dalam **waktu linear $O(N)$** menggunakan *clause premise counter* dan *agenda queue*. | Menjadi fondasi matematis algoritme **Agenda-Driven Forward Chaining** (`PL-FC-Entails?`) yang jauh lebih efisien dibanding *Naive Forward Chaining* berulang $O(R^2 \cdot P)$. |
| 3 | **Olave, Rajkovič, & Bohanec (1989)** — *Expert Systems in Public Administration* | Studi kasus asli penerapan sistem pakar untuk penerimaan siswa sekolah negeri di Ljubljana guna menghasilkan penjelasan objektif. | Memberikan landasan kontekstual domain pendidikan dan pentingnya fasilitas penjelasan (*Explanation Facility*). |
| 4 | **Bohanec & Rajkovič (1990)** — *Sistemica* | Merumuskan kerangka **DEX (*Decision EXpert*)**: sistem pakar multi-atribut berbasis pohon konsep hierarkis kualitatif. | Menjadi dasar perancangan **Basis Pengetahuan Hierarkis 2 Lapisan** (Fakta Input $\rightarrow$ Fakta Antara $\rightarrow$ Keputusan) agar 15 aturan mampu mencakup ribuan kombinasi secara ringkas. |
| 5 | **Zupan, Bohanec, Bratko, & Demšar (1997)** — *ICML-97* | Menunjukkan bagaimana **dekomposisi fungsi (*function decomposition*)** pada dataset UCI Nursery mereduksi kompleksitas kombinatorial aturan secara drastis dibanding representasi datar. | Membuktikan secara matematis mengapa penggunaan fakta antara (*intermediate predicates*) menghasilkan **cakupan (*coverage*) paling efektif** pada batas 10–15 aturan. |
| 6 | **Giarratano & Riley (2005)** — *Expert Systems: Principles and Programming* | Merumuskan arsitektur standar sistem produksi (CLIPS/OPS5) serta strategi **Conflict Resolution**: *Refractoriness*, *Salience*, *Specificity*, *LEX*, dan *MEA*. | Menjadi acuan utama implementasi modul **Conflict Resolver** dan eksperimen pembanding antar-strategi resolusi konflik. |
| 7 | **Negnevitsky (2011)** — *Artificial Intelligence: A Guide to Intelligent Systems* | Membandingkan karakteristik *data-driven* (*Forward Chaining*) vs *goal-driven* (*Backward Chaining*) serta manajemen ketidakpastian/konflik basis aturan. | Menjadi dasar kombinasi **Forward Chaining** (inferensi klasifikasi utama) dan **Backward Chaining** (pengayaan verifikasi hipotesis spesifik). |
| 8 | **Rudin (2019)** — *Nature Machine Intelligence* | Mengkritisi bahaya penjelasan *post-hoc* pada model *black-box* untuk keputusan berdampak tinggi dan merekomendasikan model berbasis aturan yang transparan. | Memperkuat argumen etika, transparansi jejak aturan (*HOW* & *WHY-NOT trace*), serta akuntabilitas keputusan pendidikan. |
| 9 | **Russell & Norvig (2020)** — *Artificial Intelligence: A Modern Approach (4th ed.)* | Formalisasi *Knowledge-Based Agents*, logika proposisional/predikat, sifat *soundness* & *completeness* inferensi klausa pasti (*definite clauses*). | Menjadi acuan standar struktur agen logis, notasi formal *Knowledge Base*, dan penjaminan terminasi (*fixpoint*). |

---

## 3. Eksplorasi Alternatif & Pemilihan Metode Paling Efisien dan Efektif

Untuk menjawab pertanyaan ***"Metode apa yang paling efisien dan efektif serta paling sesuai dengan tujuan Proyek Topik 3?"***, kita perlu meninjau masalah dari **4 dimensi rekayasa sistem pakar**:
1. **Efektivitas Representasi Basis Aturan** (Bagaimana 10–15 aturan bisa mencakup ruang keadaan $12.960$ kombinasi sekaligus menunjukkan rantai inferensi?)
2. **Efisiensi Mesin Inferensi Utama** (Bagaimana *Forward Chaining* mandiri dieksekusi paling cepat tanpa pemindaian berulang yang mubazir?)
3. **Efektivitas Resolusi Konflik** (Bagaimana menjamin konsistensi saat beberapa aturan keputusan aktif bersamaan?)
4. **Efisiensi Pembuktian Hipotesis Spesifik** (Bagaimana mengintegrasikan *Backward Chaining* sebagai pengayaan yang hemat evaluasi?)

### 3.1 Perbandingan Komprehensif Alternatif Metode

#### A. Dimensi Struktur Basis Pengetahuan (*Knowledge Representation*)

| Pendekatan | Mekanisme | Kompleksitas / Cakupan pada 10–15 Aturan | Sesuai Tujuan Topik 3? | Keputusan |
| :--- | :--- | :--- | :--- | :---: |
| **Flat Conjunctive Rules** (Aturan Datar 1 Lapis) | `IF a1 AND a2 ... AND a8 THEN keputusan` langsung dari input ke output. | **Sangat tidak efektif:** 15 aturan spesifik hanya mencakup $< 2\%$ dari 12.960 kombinasi, dan hanya berjalan 1 langkah (mirip `if-else` biasa, tanpa *chaining* nyata). | Kurang menunjukkan esensi *chaining* multi-langkah CLO3. | Ditolak |
| **Hierarchical Predicate Rules (DEX-Inspired 2-Layer Decomposition)** | Mengabstraksi fakta input menjadi **Fakta Antara** (Lapisan 1), lalu memetakan fakta antara ke **Keputusan** (Lapisan 2) dengan dukungan himpunan nilai terbatas (`OR`/`IN`). | **Sangat efektif:** Mereduksi kombinasi secara multiplikatif (Zupan et al., 1997). Uji empiris 15 aturan mencapai **cakupan 83,70% (10.848/12.960 data)** dengan rantai inferensi **2–3 langkah**. | **Sangat sesuai** (menampilkan rantai logika yang jelas & modular). | **DIPILIH** |

#### B. Dimensi Algoritme Mesin Inferensi (*Forward Chaining Engine* — Wajib Mandiri)

| Algoritme Forward Chaining | Cara Kerja | Kompleksitas Waktu per Kasus | Kelebihan & Kekurangan | Keputusan |
| :--- | :--- | :--- | :--- | :---: |
| **1. Naive Iterative Scan FC** | Setiap iterasi mengecek ulang seluruh aturan $R$ dan seluruh premis $P$ dari awal sampai tidak ada fakta baru. | $O(I \cdot R \cdot P)$, kasus terburuk **$O(R^2 \cdot P)$** | Mudah ditulis, namun boros evaluasi premis berulang terutama saat diuji massal pada 12.960 baris data. | Digunakan sebagai **Baseline Pembanding** |
| **2. Full Rete Network** (Forgy, 1982) | Membangun graf *Alpha-Beta Join Nodes* penuh dengan penyimpanan memori parsial untuk variabel *First-Order Logic* kompleks. | $O(\Delta F)$ per perubahan fakta | Sangat cepat untuk ribuan aturan ber-variabel bebas, tetapi *over-engineered* untuk 15 aturan predikat *ground* dan menyulitkan keterbacaan *trace* akademik. | Tidak perlu versi penuh |
| **3. Agenda-Driven Indexed Forward Chaining** (*Dowling–Gallier + Alpha Fact Index*) | Membangun **Inverted Fact-to-Rule Index** sekali di awal + **Counter Klausul Belum Terpenuhi** + **Antrean Agenda Fakta**. Hanya aturan yang terhubung dengan fakta baru di agenda yang diperiksa! | **$O(N + K)$ Linear!** ($N$ = jumlah fakta, $K = \sum |premis|$ ukuran total KB) | **Titik manis optimal (*sweet spot*):** Waktu linear, nol pemeriksaan premis mubazir, struktur Python bersih, mandiri 100%, dan menghasilkan *trace* per siklus yang presisi. | **METODE UTAMA TERPILIH** |

#### C. Dimensi Strategi Resolusi Konflik (*Conflict Resolution*)

| Strategi | Kriteria Pemilihan Aturan di *Conflict Set* | Perilaku pada Kasus Konflik | Keputusan |
| :--- | :--- | :--- | :---: |
| **Rule Ordering (First-Match)** | Urutan penulisan aturan di *Knowledge Base* (indeks terkecil menang). | **Rentan salah klasifikasi** jika aturan umum ditulis sebelum aturan pengecualian spesifik. | **Baseline Eksperimen** |
| **Hierarchical LEX-Salience (`Refractoriness + Salience + Specificity + Recency`)** | (1) Cegah pengulangan aturan (*Refractoriness*), (2) Prioritas bobot pakar (*Salience*), (3) Jumlah kondisi spesifik (*Specificity*), (4) Kebaruan fakta antara (*Recency*). | **Sangat konsisten & efektif:** Aturan keselamatan/veto (`health=not_recom`) dan aturan darurat spesifik selalu mengungguli aturan umum secara deterministik. | **METODE UTAMA TERPILIH** |

#### D. Dimensi Pengayaan Inferensi (*Backward Chaining*)
- **Metode Pengayaan Terpilih:** **Goal-Driven Backward Chaining dengan *Memoization* (`proven_cache`) dan *Cycle Detection* (`active_goals`)**.
- **Alasan Efisiensi:** Jika pengguna hanya ingin menguji satu hipotesis target (misal: *"Apakah pendaftar X berhak mendapat `spec_prior`?"*), *Backward Chaining* bersifat *lazy evaluation*—hanya memeriksa aturan yang konklusinya cocok dengan *goal* tersebut dan langsung berhenti begitu salah satu syarat mutlak (misal kesehatan) gagal, tanpa perlu menurunkan fakta antara lain yang tidak relevan.

---

## 4. Rancangan Detail Arsitektur, Basis Pengetahuan (15 Aturan), dan Algoritme

### 4.1 Arsitektur Lengkap Sistem Pakar Usulan

```mermaid
flowchart TD
    subgraph Input_Layer["1. Lapisan Input & Pra-pemrosesan"]
        RAW["Data Kasus Uji / UCI Nursery (8 Atribut)"] --> AUDIT["Validator & Fact Encoder (Normalisasi string, mis. nonprob, & format predikat)"]
    end

    subgraph Core_Memory["2. Memori & Indeks Pengetahuan"]
        KB["Knowledge Base (15 Aturan Hierarkis R1-R15)"] --> IDX["Alpha / Inverted Fact Index (Pemetaan Fakta -> Daftar Aturan Terkait)"]
        AUDIT --> WM["Working Memory (Fakta Awal + Timestamp Recency)"]
        AUDIT --> AG["Agenda Queue (Antrean Fakta Baru Belum Diproses)"]
    end

    subgraph Engine_Layer["3. Mesin Inferensi Ganda (Mandiri)"]
        AG --> AFC["Agenda-Driven Indexed Forward Chaining (O(K) Linear)"]
        IDX --> AFC
        WM <--> AFC
        AFC --> CS["Conflict Set (Aturan yang Semua Klausulnya Terpenuhi)"]
        CS --> CR["Hierarchical Conflict Resolver (Refractoriness -> Salience -> Specificity -> Recency)"]
        CR --> FIRE["Rule Firing (Tambah Fakta Baru ke WM & Agenda)"]
        FIRE --> AG

        GOAL["Query Hipotesis Spesifik (Opsional)"] --> BC["Memoized Backward Chaining (Goal-Driven + Cycle Detection)"]
        KB --> BC
        WM --> BC
    end

    subgraph Explain_Layer["4. Dual-Mode Explanation & Evaluasi"]
        FIRE --> TR["HOW Tracer (Jejak Iterasi, DAG Fakta Antara, & Log Konflik)"]
        CR --> TR
        AFC --> WN["WHY-NOT Diagnostics (Analisis Near-Miss Premis saat Undecided)"]
        BC --> TR
        TR --> OUT["Keputusan Akhir + Penjelasan Naratif + Metrik Evaluasi"]
        WN --> OUT
    end
```
*Gambar 4. Arsitektur lengkap Sistem Pakar usulan yang menggabungkan efisiensi pengindeksan fakta, resolusi konflik bertingkat, dan penjelasan dua arah (`HOW` & `WHY-NOT`).*

---

### 4.2 Rancangan Basis Pengetahuan Optimal (Tepat 15 Aturan: `R1`–`R15`)

Basis pengetahuan dirancang terdiri atas **8 aturan Lapisan 1 (Fakta Antara)** dan **7 aturan Lapisan 2 (Keputusan Akhir)**. Desain ini memungkinkan rantai inferensi hingga **3 tahap berurutan** (contoh: Fakta Input $\xrightarrow{R6}$ `tekanan_ekonomi(tinggi)` $\xrightarrow{R7}$ `kerentanan_keluarga(tinggi)` $\xrightarrow{R11/R13}$ `keputusan(...)`).

```mermaid
flowchart LR
    subgraph Input_Facts["Fakta Input (8 Atribut)"]
        F_H["health(...)"]
        F_HN["has_nurs(...)"]
        F_FI["finance(...)"]
        F_HO["housing(...)"]
        F_SO["social(...)"]
        F_FO["form(...)"]
        F_CH["children(...)"]
    end

    subgraph Inter_Step1["Fakta Antara Tahap 1"]
        I_SK1["status_kesehatan(ditolak) [R1]"]
        I_SK2["status_kesehatan(butuh_perhatian) [R2]"]
        I_SK3["status_kesehatan(layak) [R3]"]
        I_KA1["kondisi_asuh(darurat) [R4]"]
        I_KA2["kondisi_asuh(memadai) [R5]"]
        I_TE["tekanan_ekonomi(tinggi) [R6]"]
    end

    subgraph Inter_Step2["Fakta Antara Tahap 2"]
        I_KKT["kerentanan_keluarga(tinggi) [R7]"]
        I_KKR["kerentanan_keluarga(rendah) [R8]"]
    end

    subgraph Decisions["Keputusan Akhir (Lapisan 2)"]
        D_NR["keputusan(not_recom) [R9]"]
        D_SP["keputusan(spec_prior) [R10, R11]"]
        D_PR["keputusan(priority) [R12, R13, R14]"]
        D_RC["keputusan(recommend) [R15]"]
    end

    F_H --> I_SK1 & I_SK2 & I_SK3
    F_HN --> I_KA1 & I_KA2
    F_FI & F_HO --> I_TE
    I_TE & F_SO & F_FO & F_CH --> I_KKT
    F_FI & F_HO & F_SO --> I_KKR

    I_SK1 --> D_NR
    I_SK2 & I_KA1 --> D_SP
    I_SK3 & I_KA1 & I_KKT --> D_SP
    I_SK3 & I_KA1 --> D_PR
    I_SK2 & I_SK3 & I_KKT --> D_PR
    I_SK2 & I_KA2 --> D_PR
    I_SK3 & I_KA2 & I_KKR --> D_RC
```
*Gambar 5. Graf ketergantungan aturan (Rule Dependency Graph) 3 tingkat kedalaman dari fakta input hingga keputusan akhir.*

#### Tabel Spesifikasi Lengkap 15 Aturan IF–THEN (*Knowledge Base*)

> **Keterangan Notasi:**  
> Operator konjungsi ditulis `AND` ($\land$). Untuk menjaga keringkasan 15 aturan tanpa kehilangan formalisme logika, klausa nilai himpunan pada atribut yang sama ditulis dengan disjungsi terbatas `(p(v1) OR p(v2))` yang secara internal dinormalisasi menjadi pemenuhan *clause slot* tunggal pada mesin inferensi. *Specificity* dihitung dari banyaknya syarat kondisi konjungtif (`AND`) yang wajib dipenuhi.

| ID | Lapis | Aturan Logika (`IF <Premis> THEN <Konklusi>`) | Salience | Specificity | Rasionalitas Domain |
| :---: | :---: | :--- | :---: | :---: | :--- |
| **R1** | L1 | `IF health(not_recom) THEN status_kesehatan(ditolak)` | 100 | 1 | Syarat medis tidak memenuhi kelayakan masuk. |
| **R2** | L1 | `IF health(priority) THEN status_kesehatan(butuh_perhatian)` | 85 | 1 | Kondisi medis anak memerlukan perhatian/prioritas layanan. |
| **R3** | L1 | `IF health(recommended) THEN status_kesehatan(layak)` | 80 | 1 | Kondisi medis anak sehat/direkomendasikan penuh. |
| **R4** | L1 | `IF (has_nurs(critical) OR has_nurs(very_crit)) THEN kondisi_asuh(darurat)` | 85 | 1 | Pengasuhan anak saat ini berada pada level kritis/sangat kritis. |
| **R5** | L1 | `IF (has_nurs(proper) OR has_nurs(less_proper)) THEN kondisi_asuh(memadai)` | 75 | 1 | Pengasuhan dasar anak saat ini masih cukup tertangani. |
| **R6** | L1 | `IF finance(inconv) AND (housing(critical) OR housing(less_conv)) THEN tekanan_ekonomi(tinggi)` | 80 | 2 | Ketidakstabilan finansial disertai hunian kurang/tidak layak. |
| **R7** | L1 | `IF tekanan_ekonomi(tinggi) AND (social(problematic) OR form(incomplete) OR form(foster) OR children(3) OR children(more)) THEN kerentanan_keluarga(tinggi)` | 80 | 2 | *Chaining tahap 2*: Tekanan ekonomi diperberat masalah sosial, keluarga tak utuh/asuh, atau beban banyak anak. |
| **R8** | L1 | `IF finance(convenient) AND (housing(convenient) OR housing(less_conv)) AND (social(nonprob) OR social(slightly_prob)) THEN kerentanan_keluarga(rendah)` | 70 | 3 | Kondisi finansial, tempat tinggal, dan sosial keluarga stabil. |
| **R9** | L2 | `IF status_kesehatan(ditolak) THEN keputusan(not_recom)` | **100** | 1 | **Aturan Veto Utama:** Kesehatan ditolak otomatis tidak direkomendasikan. |
| **R10** | L2 | `IF status_kesehatan(butuh_perhatian) AND kondisi_asuh(darurat) THEN keputusan(spec_prior)` | **95** | 2 | **Prioritas Khusus:** Anak butuh perhatian medis sekaligus darurat pengasuhan. |
| **R11** | L2 | `IF status_kesehatan(layak) AND kondisi_asuh(darurat) AND kerentanan_keluarga(tinggi) THEN keputusan(spec_prior)` | **95** | 3 | **Prioritas Khusus (Pengecualian Spesifik atas R12/R13):** Sehat tetapi darurat asuh dan keluarga sangat rentan. |
| **R12** | L2 | `IF status_kesehatan(layak) AND kondisi_asuh(darurat) THEN keputusan(priority)` | **80** | 2 | **Prioritas Reguler:** Anak sehat namun mengalami darurat pengasuhan. |
| **R13** | L2 | `IF (status_kesehatan(layak) OR status_kesehatan(butuh_perhatian)) AND kerentanan_keluarga(tinggi) THEN keputusan(priority)` | **80** | 2 | **Prioritas Reguler:** Anak layak secara medis dan berasal dari keluarga berkerentanan tinggi. |
| **R14** | L2 | `IF status_kesehatan(butuh_perhatian) AND kondisi_asuh(memadai) THEN keputusan(priority)` | **75** | 2 | **Prioritas Reguler:** Pengasuhan rumah memadai tetapi kondisi kesehatan anak memerlukan prioritas. |
| **R15** | L2 | `IF status_kesehatan(layak) AND kondisi_asuh(memadai) AND kerentanan_keluarga(rendah) THEN keputusan(recommend)` | **65** | 3 | **Rekomendasi Reguler:** Anak sehat, pengasuhan memadai, dan keluarga stabil. |

#### Verifikasi Empiris Kinerja Desain 15 Aturan pada 12.960 Data UCI Nursery
Hasil simulasi awal basis pengetahuan `R1`–`R15` di atas terhadap seluruh 12.960 instansi `nursery.data` membuktikan efektivitas struktur hierarkis ini:
- **Total Cakupan Aturan (*Rule Coverage*):** **10.848 dari 12.960 instansi (83,70%)** berhasil diputuskan hanya dengan 15 aturan!
- **Distribusi Keputusan (dengan Resolusi Konflik *Salience + Specificity*):**
  - `not_recom`: **4.320 instansi (33,33%)**
  - `priority`: **3.936 instansi (30,37%)**
  - `spec_prior`: **2.208 instansi (17,04%)**
  - `recommend`: **384 instansi (2,96%)**
- **Kasus Konflik Keputusan yang Terdeteksi & Terselesaikan:** **960 instansi (7,41%)** memicu lebih dari satu kandidat keputusan berbeda (mis. `R11 -> spec_prior` sekaligus `R12 & R13 -> priority`, atau `R10 -> spec_prior` sekaligus `R13 -> priority`), sehingga menyediakan ruang uji empiris yang sangat kaya untuk membandingkan strategi resolusi konflik!
- **Kasus `undecided` (Di Luar Cakupan Aturan):** **2.112 instansi (16,30%)** — contohnya pendaftar dengan `has_nurs(improper)` yang tidak masuk kategori `darurat` maupun `memadai` serta tidak mengalami `kerentanan_keluarga(tinggi)`. Ini membuktikan sistem tidak memaksakan kesimpulan semu ketika aturan tidak terpenuhi.

---

### 4.3 Detail Mekanisme Efisiensi Mesin Inferensi

#### A. Perbandingan Alur *Naive Forward Chaining* vs *Agenda-Driven Indexed Forward Chaining*

Pada **Agenda-Driven Indexed Forward Chaining**:
1. Saat inisialisasi *Knowledge Base*, sistem membangun kamus terbalik `fact_index[fakta] -> [(rule_id, clause_idx), ...]`.
2. Setiap aturan $r$ memiliki penghitung `unsatisfied_count[r]` = banyaknya klausa konjungtif pada premis $r$.
3. Setiap fakta awal dimasukkan ke *Working Memory* (dengan nomor urut `timestamp`) dan ke `agenda_queue`.
4. Selama `agenda_queue` atau `conflict_set` belum kosong:
   - Ambil semua fakta baru di `agenda_queue`; untuk tiap fakta $f$, hanya kunjungi pasangan `(rule_id, clause_idx)` yang terdaftar di `fact_index[f]`. Jika klausa tersebut belum ditandai terpenuhi, tandai terpenuhi dan kurangi `unsatisfied_count[rule_id]` sebesar 1.
   - Begitu `unsatisfied_count[rule_id] == 0` dan aturan belum pernah dipicu (*Refractoriness*), masukkan `rule_id` ke **Conflict Set**!
   - Pilih **1 aturan terbaik** dari *Conflict Set* melalui **Conflict Resolver**, eksekusi konklusinya ke *Working Memory* & `agenda_queue`, catat pada *Inference Trace*, lalu ulangi hingga mencapai titik tetap (*fixpoint*).

```mermaid
flowchart TD
    subgraph Naive_FC["A. Naive Iterative Forward Chaining - O(R^2 * P)"]
        N1["Iterasi i: Mulai dari Aturan R1 s.d. R15"] --> N2["Cek ulang semua premis tiap aturan ke Working Memory"]
        N2 --> N3{"Ada aturan baru terpicu?"}
        N3 -- "Ya (Ulang pindai semua R1-R15 lagi!)" --> N1
        N3 -- "Tidak" --> N4["Selesai (Banyak pengecekan premis berulang)"]
    end

    subgraph Indexed_FC["B. Agenda-Driven Indexed Forward Chaining - O(K) Linear"]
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
*Gambar 6. Perbandingan mekanisme Naive Forward Chaining vs Agenda-Driven Indexed Forward Chaining yang diusulkan.*

---

#### B. Hierarki Strategi Resolusi Konflik & Penanganan Kasus Khusus

Ketika *Conflict Set* memiliki beberapa kandidat aturan siap pakai—atau ketika terbentuk lebih dari satu kandidat `keputusan(...)` yang berbeda—sistem menjalankan pohon resolusi berikut:

```mermaid
flowchart TD
    CS["Conflict Set: Kandidat Aturan Siap Dipicu {Ra, Rb, ...}"] --> REF["1. Filter Refractoriness: Buang aturan yang sudah pernah dipicu"]
    REF --> SAL{"2. Bandingkan Salience (Prioritas Pakar)"}
    SAL -- "Ada nilai tertinggi tunggal" --> WIN["Pilih Aturan Pemenang"]
    SAL -- "Seri (Tie)" --> SPEC{"3. Bandingkan Specificity (Jumlah Kondisi AND)"}
    SPEC -- "Ada yang lebih spesifik" --> WIN
    SPEC -- "Seri (Tie)" --> REC{"4. Bandingkan Recency (Timestamp Fakta Premis Terbaru - Prinsip LEX)"}
    REC -- "Ada fakta lebih baru" --> WIN
    REC -- "Seri (Tie)" --> ORD["5. Tie-Breaker Akhir: Urutan Definisi Aturan (R_id terkecil)"]
    ORD --> WIN

    WIN --> EXEC["Eksekusi Konklusi & Rekam ke Inference Trace"]
    EXEC --> CHECK_DEC{"Apakah aturan ini menghasilkan keputusan(X) padahal keputusan(Y) (X != Y) juga terpicu/kandidat?"}
    CHECK_DEC -- "Ya" --> LOG_CONF["Catat ke Conflict Log: Aturan yang kalah, alasan dikalahkan (Salience/Specificity), & keputusan pemenang"]
    CHECK_DEC -- "Tidak" --> NEXT["Lanjut Siklus Berikutnya"]
    LOG_CONF --> NEXT
```
*Gambar 7. Pohon keputusan Hierarchical Conflict Resolution (menggabungkan prinsip Salience, Specificity, dan LEX Recency).*

---

#### C. Mekanisme Pengayaan: *Memoized Goal-Driven Backward Chaining*

```mermaid
sequenceDiagram
    autonumber
    participant U as Evaluator / Pengguna
    participant BC as Backward Chaining Engine
    participant Cache as Memoization & Cycle Guard
    participant KB as Knowledge Base (Goal Index)
    participant WM as Working Memory (Fakta Awal)

    U->>BC: prove(goal = "keputusan(spec_prior)")
    BC->>Cache: Cek apakah goal ada di WM / proven_cache / active_goals?
    Cache-->>BC: Belum ada (Tandai active_goals += keputusan(spec_prior))
    BC->>KB: Ambil aturan ber-konklusi keputusan(spec_prior) (Urut Salience: R10, R11)
    KB-->>BC: Kandidat [R10, R11]

    Note over BC,WM: Uji cabang pertama (R10): status_kesehatan(butuh_perhatian) AND kondisi_asuh(darurat)
    BC->>BC: Sub-goal 1: prove("status_kesehatan(butuh_perhatian)") via R2
    BC->>WM: Cek fakta dasar "health(priority)"
    WM-->>BC: False (Misal pendaftar memiliki health(recommended))
    Note over BC: Short-circuit evaluasi R10! Langsung pindah ke R11 tanpa cek sisa premis R10!

    Note over BC,WM: Uji cabang kedua (R11): status_kesehatan(layak) AND kondisi_asuh(darurat) AND kerentanan_keluarga(tinggi)
    BC->>WM: Sub-goal 1 via R3 -> cek "health(recommended)" (True, simpan ke proven_cache)
    BC->>WM: Sub-goal 2 via R4 -> cek "has_nurs(critical/very_crit)" (True, simpan ke proven_cache)
    BC->>BC: Sub-goal 3 via R7 -> rekursif ke R6 -> cek finance & housing + social/form/children (True)
    BC->>Cache: Simpan "keputusan(spec_prior)" = True beserta Proof Tree
    BC-->>U: Hasil: TERBUKTI (True) + Pohon Bukti [R3, R4, R6 -> R7 -> R11]
```
*Gambar 8. Alur pengayaan Backward Chaining dengan short-circuit evaluation, memoization, dan cycle guard.*

---

## 5. Rancangan Kasus Uji (*Test Cases*), Eksperimen Pembanding, dan Evaluasi

### 5.1 Rancangan 7 Kasus Uji Terstruktur (Melebihi Minimal 5 Kasus Wajib)

Seluruh skenario wajib pada panduan (normal, berkonflik, tidak terpenuhi, dan tidak dapat memberikan keputusan/fakta tak lengkap) telah dipetakan ke kasus uji konkret berikut:

| Kode | Kategori Skenario Uji | Fakta Input Kasus | Jejak Aturan yang Diharapkan (*Expected Trace*) | Keputusan Akhir | Tujuan Pengujian Utama |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **TC-01** | Normal — Rekomendasi Reguler | `usual, proper, complete, 1, convenient, convenient, nonprob, recommended` | `R3` $\rightarrow$ `R5` $\rightarrow$ `R8` $\rightarrow$ **`R15`** | `recommend` | Memvalidasi inferensi 2 lapis untuk keluarga stabil dan anak sehat. |
| **TC-02** | Rantai 3 Tahap — Prioritas Reguler | `usual, improper, incomplete, 2, critical, inconv, problematic, recommended` | `R3` $\rightarrow$ `R6` $\rightarrow$ `R7` $\rightarrow$ **`R13`** | `priority` | Memvalidasi *multi-step chaining* 3 tingkat (`Input -> R6 -> R7 -> R13`) saat `has_nurs(improper)`. |
| **TC-03** | Darurat Asuh & Medis — Prioritas Khusus | `pretentious, very_crit, complete, 2, convenient, convenient, nonprob, priority` | `R2` $\rightarrow$ `R4` $\rightarrow$ `R8` $\rightarrow$ **`R10`** | `spec_prior` | Memvalidasi kombinasi urgensi medis dan pengasuhan darurat. |
| **TC-04** | Veto Kelayakan Kesehatan | `great_pret, very_crit, foster, more, critical, inconv, problematic, not_recom` | `R1` $\rightarrow$ `R4` $\rightarrow$ `R6` $\rightarrow$ `R7` $\rightarrow$ **`R9`** | `not_recom` | Menguji bahwa meskipun seluruh kondisi darurat/sosial terpenuhi, veto kesehatan (`R9`, Salience 100) mutlak menolak rekomendasi dan tidak terpicu aturan prioritas lain. |
| **TC-05** | **Konflik Aturan (*Exception vs General Rule*)** | `usual, critical, foster, more, critical, inconv, problematic, recommended` | Fakta antara: `R3`, `R4`, `R6` $\rightarrow$ `R7`. **Conflict Set Keputusan:** `R11` (`spec_prior`, Sal=95, Spec=3) **berkonflik dengan** `R12` (`priority`, Sal=80, Spec=2) & `R13` (`priority`, Sal=80, Spec=2). | `spec_prior` *(pada LEX/Salience)* vs `priority` *(jika urutan naif terbalik)* | Membuktikan deteksi konflik eksplisit dan keunggulan resolusi berbasis *Salience + Specificity* dibanding *Rule Ordering* naif. |
| **TC-06** | **Aturan Keputusan Tidak Terpenuhi (*Unmatched / Grey-Zone*)** | `usual, improper, complete, 1, convenient, convenient, nonprob, recommended` | `R3` (`layak`) dan `R8` (`kerentanan_rendah`) terpicu, namun `has_nurs(improper)` membuat **`R4` & `R5` tidak terpenuhi**, sehingga `R11, R12, R13, R14, R15` semuanya gagal dipicu. | **`undecided`** | Menguji kejujuran sistem saat menghadapi kombinasi abu-abu serta menguji modul *WHY-NOT Diagnostics* (melaporkan `R15` kurang syarat `kondisi_asuh(memadai)`). |
| **TC-07** | **Fakta Input Tidak Lengkap (*Incomplete Evidence*)** | Hanya diketahui: `finance(inconv)`, `housing(critical)`, `social(problematic)` *(atribut `health` & `has_nurs` belum diisi)* | `R6` $\rightarrow$ `R7` (`kerentanan_keluarga(tinggi)`) berhasil diturunkan, tetapi tidak ada aturan Lapisan 2 yang dapat dipicu karena `status_kesehatan(...)` belum diketahui. | **`undecided`** | Menguji ketahanan sistem terhadap data parsial/tidak lengkap tanpa *error* dan kemampuan menjelaskan atribut apa yang masih dibutuhkan. |

---

### 5.2 Rancangan Eksperimen Pembanding (Kewajiban Poin 3d Ketentuan Umum)

Agar analisis ilmiah tajam dan terukur secara kuantitatif, dirancang **3 skenario eksperimen pembanding**:

1. **Eksperimen 1 — Efisiensi Mesin Inferensi (*Naive Iterative FC* vs *Agenda-Driven Indexed FC*):**
   - **Objek Uji:** Eksekusi seluruh **12.960 instansi** UCI Nursery.
   - **Metrik yang Diukur:** Total jumlah pemeriksaan klausul premis (*premise evaluations*), rata-rata iterasi per kasus, dan total waktu eksekusi (*wall-clock time* dalam milidetik), sambil memverifikasi bahwa hasil keputusan kedua mesin **100% identik**.
2. **Eksperimen 2 — Konsistensi Strategi Resolusi Konflik (*Rule Ordering* vs *Specificity-Only* vs *Hierarchical Salience + Specificity + Recency*):**
   - **Objek Uji:** Kasus-kasus yang memicu lebih dari satu aturan keputusan (**960 instansi berkonflik** pada dataset + kasus uji konflik sintetis).
   - **Metrik yang Diukur:** Jumlah pergeseran kelas keputusan (khususnya kasus darurat ganda `spec_prior` yang terdegradasi menjadi `priority` jika urutan aturan diubah/diacak — *order sensitivity test*).
3. **Eksperimen 3 (Pengayaan) — *Forward Chaining* vs *Memoized Backward Chaining* pada Query Spesifik:**
   - **Objek Uji:** Menjawab query tunggal `keputusan(spec_prior)?` dan `keputusan(not_recom)?` pada `TC-01` s.d. `TC-07` serta sampel dataset.
   - **Metrik yang Diukur:** Jumlah aturan dan fakta dasar yang perlu diperiksa untuk membuktikan/menolak hipotesis.

---

### 5.3 Rencana Metrik Evaluasi & Kerangka Analisis Keterbatasan

| Dimensi Evaluasi | Metrik / Indikator Kuantitatif & Kualitatif | Target / Fokus Analisis |
| :--- | :--- | :--- |
| **1. Kebenaran Inferensi** | Akurasi kesesuaian terhadap *ground-truth test cases* (`TC-01` s.d. `TC-07`) & verifikasi manual jejak logika. | **100% valid** secara deduktif (*soundness* terhadap *Knowledge Base*). |
| **2. Cakupan Aturan (*Rule Coverage*)** | $\text{Coverage} = \frac{N_{\text{terputuskan}}}{12.960} \times 100\%$ serta proporsi kasus `undecided`. | Mencapai **83,70%** dengan 15 aturan; memetakan profil kombinasi atribut dari **16,30%** kasus `undecided`. |
| **3. Konsistensi Keputusan** | Tingkat invariansi keputusan terhadap pengacakan urutan penulisan aturan di *Knowledge Base* (*Order-Invariance Score*). | *Hierarchical Conflict Resolver* harus **100% order-invariant** saat bobot *Salience/Specificity* membedakan aturan konflik. |
| **4. Kemampuan Penjelasan (*Explainability*)** | Kelengkapan *HOW Trace* (iterasi, aturan, fakta baru, konflik) dan *WHY-NOT Diagnostics* (*missing premises* pada aturan terdekat). | Setiap kasus uji memiliki tabel jejak langkah demi langkah dan penjelasan bahasa alami yang mudah diaudit. |
| **5. Analisis Kesalahan & Keterbatasan** | Evaluasi kelemahan struktural sistem pakar berbasis aturan murni. | Membahas *cliff effect / brittleness* pada batas kategori, *knowledge acquisition bottleneck*, ketiadaan bobot probabilitas (*uncertainty*), serta perbandingan deskriptif (bukan validasi kebijakan) terhadap label UCI Nursery. |

---

## 6. Daftar Pustaka

1. Bohanec, M., & Rajkovič, V. (1990). DEX: An expert system shell for decision support. *Sistemica*, 1(1), 145–157.
2. Bohanec, M., & Zupan, B. (1997). *Nursery* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5P88W (https://archive.ics.uci.edu/dataset/76/nursery)
3. Dowling, W. F., & Gallier, J. H. (1984). Linear-time algorithms for testing the satisfiability of propositional Horn formulae. *The Journal of Logic Programming*, 1(3), 267–284. https://doi.org/10.1016/0743-1066(84)90014-1
4. Forgy, C. L. (1982). Rete: A fast algorithm for the many pattern/many object pattern match problem. *Artificial Intelligence*, 19(1), 17–37. https://doi.org/10.1016/0004-3702(82)90020-0
5. Giarratano, J. C., & Riley, G. D. (2005). *Expert systems: Principles and programming* (4th ed.). Thomson Course Technology.
6. Negnevitsky, M. (2011). *Artificial intelligence: A guide to intelligent systems* (3rd ed.). Pearson Education Limited.
7. Olave, M., Rajkovič, V., & Bohanec, M. (1989). An application for admission in public school systems. In I. Th. M. Snellen, W. B. H. J. van de Donk, & J.-P. Baquiast (Eds.), *Expert systems in public administration* (pp. 145–160). Elsevier Science Publishers (North-Holland).
8. Rudin, C. (2019). Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead. *Nature Machine Intelligence*, 1(5), 206–215. https://doi.org/10.1038/s42256-019-0048-x
9. Russell, S., & Norvig, P. (2020). *Artificial intelligence: A modern approach* (4th ed.). Pearson.
10. Zupan, B., Bohanec, M., Bratko, I., & Demšar, J. (1997). Machine learning by function decomposition. In *Proceedings of the Fourteenth International Conference on Machine Learning (ICML '97)* (pp. 421–429). Morgan Kaufmann.
