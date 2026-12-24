# Sistem Pakar Berbasis Aturan dan Inferensi Logis

**Proyek Akhir Kecerdasan Buatan (`KOM1327`) — Topik 3 · Kelompok 17**  
Program Studi Ilmu Komputer, IPB University · Tahun Akademik 2026/2027  
Repositori: https://github.com/rafaelatantya/Project-AI-3

---

## Anggota Kelompok 17

| Peran | Nama Lengkap | NIM | Fokus Utama |
| :--- | :--- | :--- | :--- |
| **Anggota A** | Azalia Noverizqy Aqila Pramono | `M0403241123` | Formulasi masalah, skema & etika, tinjauan metode, ekstraksi aturan ID3 & KB (`R1`–`R15`) |
| **Anggota B** | Nadya Shafwah Rizalti | `M0403241007` | Persiapan & audit dataset UCI Nursery, dokumentasi data, *fact encoder* |
| **Anggota C** | Rafael Federico Atantya | `M0403241108` | Implementasi mesin inferensi mandiri (*FC*, *BC*, resolusi konflik, *tracer*), integrasi *notebook* & demo |
| **Anggota D** | Ferdy Alfalah | `M0403241097` | Evaluasi eksperimen, visualisasi hasil, analisis keterbatasan & etika, integrasi laporan & PPT |

Rincian kontribusi dan pengungkapan penggunaan AI generatif tersedia di [docs/log_kontribusi.md](docs/log_kontribusi.md).

---

## 1. Tentang Proyek

Proyek ini membangun prototipe **Hierarchical Rule-Based Expert System** (sistem pakar berbasis aturan hierarkis) yang diimplementasikan **secara mandiri dalam Python** tanpa *library* sistem pakar siap pakai, untuk memberikan rekomendasi prioritas penerimaan pendidikan anak usia dini menggunakan [UCI Nursery Dataset](https://archive.ics.uci.edu/dataset/76/nursery).

- **Dataset:** `12.960` instansi, `8` atribut kategorikal (`parents`, `has_nurs`, `form`, `children`, `housing`, `finance`, `social`, `health`), `0` *missing values*, dan `0` duplikat.
- **Skema Output:** 4 kelas rekomendasi (`not_recom`, `spec_prior`, `priority`, `recommend`) ditambah status diagnostik `undecided` untuk kasus yang berada di luar cakupan aturan (cabang ambigu / fakta tidak lengkap).
- **Konteks Akademik & Etika:**
  - Aturan `R1`–`R15` merupakan **prototipe akademik**, bukan aturan kebijakan resmi maupun aturan asli dari dataset UCI Nursery.
  - Atribut `parents` sengaja dikecualikan pada ekstraksi aturan (*fairness-aware*) untuk memitigasi potensi bias sosial-pekerjaan.
  - Perbandingan dengan label asli dataset bersifat **analisis deskriptif**, bukan validasi kebijakan resmi.
  - Status `undecided` disertai diagnostik agar kasus abu-abu tetap ditinjau manusia (*human-in-the-loop*).

---

## 2. Metode & Arsitektur Sistem

```text
[UCI Nursery (12.960 data)]
           │
           ▼
[ID3 Decision Tree — Fairness-Aware (7 atribut, tanpa 'parents')]
   • Confidence-Threshold Pruning (τ = 70%)
   • Sub-tree Refactoring & Condition Dropping (Quinlan, 1987)
           │
           ▼
[Hierarchical Knowledge Base: 15 Aturan (R1–R15)]
   • Lapisan 1 (R1–R8): Fakta Antara
   • Lapisan 2 (R9–R15): Keputusan Akhir (Salience berbasis Purity DT)
           │
           ▼
[Mesin Inferensi Mandiri]
   • Utama     : Agenda-Driven Indexed Forward Chaining + Conflict Resolution
   • Pengayaan : Memoized Backward Chaining (verifikasi hipotesis tunggal)
           │
           ▼
[Output & Explanation Facility]
   • Keputusan (not_recom / spec_prior / priority / recommend / undecided)
   • HOW Trace (jejak inferensi & konflik) + WHY-NOT Diagnostics
```

- **Akuisisi Aturan (`src/dt_rule_extraction.py`, `src/knowledge_base.py`):** Induksi *Decision Tree* ID3 (*Entropy* & *Information Gain*) pada 7 atribut objektif (mengecualikan `parents`), kemudian ditransformasikan berdasarkan Quinlan (1987) menjadi **15 aturan 2 lapisan** (`R1`–`R8` fakta antara, `R9`–`R15` keputusan akhir dengan bobot *Salience* berbasis *Purity* pohon keputusan).
- **Mesin Inferensi Mandiri (`src/inference_engine.py`):** *Agenda-Driven Indexed Forward Chaining* ($O(N+K)$) dengan *inverted fact-to-rule index* dan penghitung premis (dibandingkan terhadap *Naive Iterative FC* sebagai *baseline*), serta *Memoized Backward Chaining* untuk query target spesifik.
- **Resolusi Konflik Hierarkis:** `Refractoriness → Salience → Specificity → Recency → Rule Order`.
- **Explanation Facility:** *HOW Trace* (urutan aturan yang terpicu dan penanganan konflik) serta *WHY-NOT Diagnostics* (premis yang belum terpenuhi saat menghasilkan `undecided`).

---

## 3. Ringkasan Hasil Evaluasi

| Aspek Evaluasi | Ringkasan Hasil |
| :--- | :--- |
| **Kebenaran Inferensi & Pengujian** | **100%** lulus pada `7/7` kasus uji (`TC-01`–`TC-07`) dan `36` *unit test* (`45` *subtest*) |
| **Efisiensi (*Naive FC* vs *Indexed FC*, $N = 12.960$)** | **100%** keputusan identik (`12.960/12.960`); evaluasi premis turun **84,81%** (`1.006.704 → 152.928`); waktu **1,35× lebih cepat** (`1.062,88 → 788,64 ms`) |
| **Konsistensi Konflik (`576` kasus `R11` vs `R14`)** | **100% *order-invariance*** (*Hierarchical*) pada 5 urutan KB vs **0%** (*Rule Ordering* saat urutan dibalik/diacak) |
| ***Memoized Backward Chaining* (`500` sampel)** | **100%** identik dengan FC; **4,84× lebih cepat** untuk query `spec_prior` dan **7,64× lebih cepat** untuk query `not_recom` |
| **Cakupan Aturan (*Rule Coverage*, $N = 12.960$)** | **80,00%** tercakup (`10.368` data), **20,00%** `undecided` (`2.592` data), **90,22%** kesesuaian deskriptif terhadap `label_4class` (*bukan validasi kebijakan resmi*) |

---

## 4. Struktur Repositori

```text
Project-AI-3/
├── README.md
├── requirements.txt
├── demo_app.py                                           # Demo web interaktif (Python stdlib)
├── data/
│   ├── README_data.md                                    # Dokumentasi sumber & persiapan dataset
│   ├── nursery.data                                      # Dataset UCI Nursery (12.960 baris)
│   ├── nursery.names                                     # Metadata resmi dataset
│   └── nursery.c45-names                                 # Metadata format C4.5
├── docs/
│   ├── Laporan Akhir Kelompok 17 - Proyek AI Topik 3.pdf # Laporan akhir proyek
│   ├── Presentasi Proyek Akhir AI - Kelompok 17.pdf      # Slide presentasi akhir
│   ├── panduan_demo_notebook.pdf                         # Panduan demo notebook
│   ├── log_kontribusi.md                                 # Log kontribusi & pengungkapan AI
│   └── progress_report_problem_dan_metode.md             # Laporan progres (masalah & metode)
├── notebooks/
│   └── topik3_sistem_pakar.ipynb                         # Notebook utama end-to-end
├── src/
│   ├── __init__.py
│   ├── data_prep.py                                      # Audit data, encoding fakta, & test cases
│   ├── dt_rule_extraction.py                             # Induksi ID3 Tree A vs B & pruning
│   ├── knowledge_base.py                                 # Knowledge Base 15 aturan (R1–R15)
│   └── inference_engine.py                               # Indexed FC, Naive FC, BC, & tracer
└── tests/
    ├── test_data_prep.py                                 # Unit test persiapan & audit data
    ├── test_dt_and_kb.py                                 # Unit test Decision Tree ID3 & KB
    └── test_inference_engine.py                          # Unit test mesin inferensi
```

---

## 5. Cara Menjalankan Proyek

### 1. Instalasi Dependensi
```bash
pip install -r requirements.txt
```

### 2. Menjalankan *Unit Test*
```bash
python -m unittest discover -s tests -v
```
*(Alternatif: `pytest -v`)*

### 3. Menjalankan Modul CLI
```bash
python -m src.data_prep
python -m src.dt_rule_extraction
python -m src.knowledge_base
python -m src.inference_engine
```

### 4. Menjalankan *Notebook* Utama
```bash
jupyter notebook notebooks/topik3_sistem_pakar.ipynb
```

### 5. Menjalankan Demo Web Interaktif
Tidak membutuhkan instalasi *library* tambahan (menggunakan Python *standard library*):
```bash
python demo_app.py
```
Lalu buka **`http://localhost:8501`** di browser.

---

## 6. Dokumen & Tautan Utama

| Dokumen / Artefak | Tautan | Keterangan |
| :--- | :--- | :--- |
| **Laporan Akhir Proyek (PDF)** | [Laporan Akhir Kelompok 17 - Proyek AI Topik 3.pdf](docs/Laporan%20Akhir%20Kelompok%2017%20-%20Proyek%20AI%20Topik%203.pdf) | Laporan lengkap proyek akhir |
| **Slide Presentasi Akhir (PDF)** | [Presentasi Proyek Akhir AI - Kelompok 17.pdf](docs/Presentasi%20Proyek%20Akhir%20AI%20-%20Kelompok%2017.pdf) | Slide presentasi hasil proyek |
| **Panduan Demo Notebook (PDF)** | [panduan_demo_notebook.pdf](docs/panduan_demo_notebook.pdf) | Panduan langkah demo *notebook* |
| **Notebook Utama (End-to-End)** | [notebooks/topik3_sistem_pakar.ipynb](notebooks/topik3_sistem_pakar.ipynb) | Pipeline lengkap data, ID3, KB, inferensi, eksperimen & visualisasi |
| **Demo Web Interaktif** | [demo_app.py](demo_app.py) | Aplikasi web lokal berbasis Python stdlib (`http://localhost:8501`) |
| **Log Kontribusi & AI Disclosure** | [docs/log_kontribusi.md](docs/log_kontribusi.md) | Pembagian kontribusi anggota & pengungkapan penggunaan AI |
| **Laporan Progres (Masalah & Metode)** | [docs/progress_report_problem_dan_metode.md](docs/progress_report_problem_dan_metode.md) | Perumusan masalah dan rancangan awal metode |
| **Dokumentasi Dataset** | [data/README_data.md](data/README_data.md) | Sumber, atribut, audit, dan prapemrosesan UCI Nursery |

---

## 7. Referensi

- Bohanec, M., & Rajkovič, V. (1990). DEX: An expert system shell for decision support. *Sistemica*, 1(1), 145–157.
- Bohanec, M., & Zupan, B. (1997). *Nursery* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5P88W
- Dowling, W. F., & Gallier, J. H. (1984). Linear-time algorithms for testing the satisfiability of propositional Horn formulae. *The Journal of Logic Programming*, 1(3), 267–284.
- Forgy, C. L. (1982). Rete: A fast algorithm for the many pattern/many object pattern match problem. *Artificial Intelligence*, 19(1), 17–37.
- Quinlan, J. R. (1987). Generating production rules from decision trees. *Proc. IJCAI-87*, 304–307.
- Rudin, C. (2019). Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead. *Nature Machine Intelligence*, 1(5), 206–215.
- Russell, S., & Norvig, P. (2020). *Artificial Intelligence: A Modern Approach* (4th ed.). Pearson.
