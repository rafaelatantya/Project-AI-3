# Log Kontribusi Anggota & Pengungkapan Penggunaan AI Generatif

## Identitas Proyek

- **Mata Kuliah:** Kecerdasan Buatan (`KOM1327`)
- **Program Studi:** Ilmu Komputer, IPB University (Tahun Akademik 2026/2027)
- **Topik Proyek:** Topik 3 — Sistem Pakar Berbasis Aturan dan Inferensi Logis (*CLO3 & CLO6*)
- **Judul:** Sistem Pakar Berbasis Aturan dan Inferensi Logis untuk Rekomendasi Prioritas Penerimaan Pendidikan Anak Usia Dini
- **Kelompok:** Kelompok 17
- **Repositori:** https://github.com/rafaelatantya/Project-AI-3

---

## 1. Ringkasan Peran & Kontribusi Anggota

> Pembagian berikut merupakan peran utama masing-masing anggota. Seluruh anggota tetap berkolaborasi dalam peninjauan kode, penyusunan laporan akhir, pembuatan slide presentasi (PPT), dan pemahaman keseluruhan solusi proyek.

| Peran | Nama Lengkap | NIM | Fokus Tanggung Jawab Utama | Artefak / Keluaran Utama |
| :--- | :--- | :--- | :--- | :--- |
| **Anggota A** | Azalia Noverizqy Aqila Pramono | `M0403241123` | Formulasi masalah, skema klasifikasi & konteks etika, tinjauan literatur & perancangan metode (*Decision Tree* ID3, Quinlan 1987, *Hierarchical Rule-Based Expert System*), perancangan 15 aturan (`R1`–`R15`) & 7 kasus uji (`TC-01`–`TC-07`), serta pengerjaan laporan dan PPT. | `src/dt_rule_extraction.py`, `src/knowledge_base.py`, `tests/test_dt_and_kb.py`, `docs/progress_report_problem_dan_metode.md`, diagram arsitektur & metodologi, laporan akhir, slide PPT. |
| **Anggota B** | Nadya Shafwah Rizalti | `M0403241007` | Pengumpulan dan persiapan dataset UCI Nursery, dokumentasi sumber & etika data, validasi integritas data & audit ekuivalensi berpasangan, konversi data ke representasi fakta predikat, serta pengerjaan laporan dan PPT. | `data/nursery.data`, `data/nursery.names`, `data/README_data.md`, `src/data_prep.py`, `tests/test_data_prep.py`, laporan akhir, slide PPT. |
| **Anggota C** | Rafael Federico Atantya | `M0403241108` | Implementasi mandiri mesin inferensi (*Forward Chaining*, *Backward Chaining*, resolusi konflik, *explanation facility*), *unit test* mesin inferensi, integrasi & reproduksibilitas *notebook*, pengelolaan repositori, serta pengerjaan laporan akhir, slide PPT, dan demo live. | `src/inference_engine.py`, `tests/test_inference_engine.py`, `notebooks/topik3_sistem_pakar.ipynb`, laporan akhir, slide PPT, demo live. |
| **Anggota D** | Ferdy Alfalah | `M0403241097` | Evaluasi hasil eksperimen (efisiensi, *order-invariance*, *rule coverage*, *FC* vs *Memoized BC*), visualisasi hasil & *inference trace*, analisis kesalahan/keterbatasan & refleksi etika, serta integrasi akhir laporan dan PPT. | Evaluasi eksperimen, visualisasi/grafik hasil, analisis keterbatasan & etika, integrasi laporan akhir, penyusunan & penyempurnaan slide PPT. |

---

## 2. Rincian Kontribusi per Anggota

### Anggota A — Azalia Noverizqy Aqila Pramono (`M0403241123`)
- Merumuskan latar belakang, ruang lingkup, format *input–output*, batasan, serta konteks etika prototipe akademik pada skenario prioritas penerimaan pendidikan usia dini.
- Melakukan tinjauan literatur pendukung (Quinlan 1987, Forgy 1982, Dowling & Gallier 1984, Bohanec & Rajkovič 1990, Rudin 2019) dan merancang pendekatan *Hierarchical Rule-Based Expert System*.
- Merevisi rancangan metode pasca *progress report* dengan menambahkan induksi *Decision Tree* ID3 (*fairness-aware* tanpa atribut `parents`) sebagai dasar objektif pembentukan aturan `R1`–`R15` beserta 7 kasus uji (`TC-01`–`TC-07`).
- Mengimplementasikan modul `src/dt_rule_extraction.py`, `src/knowledge_base.py`, dan *unit test* `tests/test_dt_and_kb.py`.
- Menyusun dokumen *progress report* (`docs/progress_report_problem_dan_metode.md`), memperbarui `README.md`, merancang diagram arsitektur sistem & diagram metodologi untuk slide PPT, serta berkontribusi pada penyusunan laporan akhir (bagian Pendahuluan/Formulasi Masalah & Metode) dan slide presentasi (PPT).

### Anggota B — Nadya Shafwah Rizalti (`M0403241007`)
- Mengumpulkan, memverifikasi, dan menyiapkan dataset UCI Nursery (`data/nursery.data`, `data/nursery.names`, `data/nursery.c45-names`).
- Mendokumentasikan sumber data, tautan, ketentuan lisensi/akademik, serta langkah pembersihan dan prapemrosesan data pada `data/README_data.md`.
- Memperkuat validasi integritas data (`src/data_prep.py`), termasuk audit ekuivalensi berpasangan antar nilai atribut serta pemeriksaan konsistensi konversi data menjadi representasi fakta predikat.
- Menambahkan dan memperluas *unit test* persiapan data pada `tests/test_data_prep.py`.
- Berkontribusi dalam penyusunan laporan akhir (bagian Dataset & Preprocessing) serta materi slide presentasi (PPT).

### Anggota C — Rafael Federico Atantya (`M0403241108`)
- Mengimplementasikan secara mandiri mesin inferensi pada `src/inference_engine.py`, meliputi *Naive Iterative Forward Chaining* (*baseline*), *Agenda-Driven Indexed Forward Chaining*, *Hierarchical Conflict Resolution* (*Refractoriness → Salience → Specificity → Recency → Rule Order*), *Memoized Backward Chaining* (pengayaan), serta *HOW Trace* dan *WHY-NOT Diagnostics*.
- Menyusun *unit test* mesin inferensi pada `tests/test_inference_engine.py` dan memastikan reproduksibilitas penuh *notebook* `notebooks/topik3_sistem_pakar.ipynb` (Tahap 0–5, eksekusi *end-to-end*).
- Mengelola repositori GitHub proyek (`Project-AI-3`) dan mengintegrasikan pembaruan dari seluruh anggota.
- Berkontribusi dalam penyusunan laporan akhir proyek, slide presentasi (PPT), serta persiapan demo live sistem.

### Anggota D — Ferdy Alfalah (`M0403241097`)
- Mengelola evaluasi kuantitatif hasil eksperimen: efisiensi *Naive FC* vs *Indexed FC* pada 12.960 data, konsistensi (*order-invariance*) resolusi konflik pada 576 kasus konflik, *rule coverage* (80,00% tercakup / 20,00% `undecided`), serta perbandingan *FC* vs *Memoized BC*.
- Membantu penyusunan visualisasi grafik hasil eksperimen dan *inference trace* agar mudah dipahami pada laporan maupun presentasi.
- Menyusun analisis kesalahan, keterbatasan sistem (*fairness–accuracy trade-off*, *brittleness*, ketiadaan penalaran probabilistik, *knowledge acquisition bottleneck*), serta refleksi etika.
- Membantu integrasi akhir dokumen laporan proyek dan penyusunan serta penyempurnaan slide presentasi (PPT).

---

## 3. Aktivitas Kolaborasi Bersama (Seluruh Anggota)

- Diskusi pemilihan topik, pembagian peran, dan kesepakatan skema klasifikasi 4 kelas (`not_recom`, `spec_prior`, `priority`, `recommend`) + status `undecided`.
- Evaluasi dan penyesuaian metode pasca masukan *progress report* (menambahkan ekstraksi aturan berbasis *Decision Tree* ID3 agar asal-usul `R1`–`R15` dapat dipertanggungjawabkan secara programatik).
- Peninjauan kode (*code review*), verifikasi hasil pengujian (*unit test* dan eksekusi *notebook* *end-to-end*), serta pengecekan ulang kesesuaian angka pada laporan akhir dan slide PPT.
- Penyusunan akhir laporan proyek (`docs/Laporan Akhir Kelompok 17 - Proyek AI Topik 3.pdf`), slide presentasi (`docs/Presentasi Proyek Akhir AI - Kelompok 17.pdf`), serta latihan dan pembagian materi presentasi/demo.

---

## 4. Pengungkapan & Disclaimer Penggunaan AI Generatif

Kelompok 17 mengungkapkan secara transparan bahwa dalam pengerjaan proyek ini kami menggunakan bantuan alat **AI generatif** (asisten berbasis LLM) secara terbatas dan bertanggung jawab sebagai alat pendukung, yaitu untuk:

1. **Bantuan Pemrograman & Pengujian:** Membantu menyusun kerangka/penulisan kode program Python (modul pada `src/`, *unit test* pada `tests/`, dan sel kode pada `notebooks/`), melakukan *refactoring*, serta membantu *debugging* ketika ditemukan galat.
2. **Eksplorasi & *Brainstorming*:** Membantu *brainstorming* ide, mengeksplorasi alternatif pendekatan/metode dan referensi awal, serta membandingkan sudut pandang analisis masalah.

### Komitmen Verifikasi & Tanggung Jawab Akademik

- **Keputusan Desain oleh Kelompok:** Seluruh keputusan utama proyek—mulai dari formulasi masalah, pemilihan metode (*Decision Tree* ID3 *fairness-aware* tanpa `parents` dan *Agenda-Driven Indexed Forward Chaining*), rancangan 15 aturan (`R1`–`R15`), 7 kasus uji (`TC-01`–`TC-07`), hingga batasan etika—ditetapkan dan disepakati oleh anggota kelompok.
- **Verifikasi Kode Mandiri:** Seluruh kode program yang mendapat bantuan AI telah **diperiksa, dipahami, diuji, dan diverifikasi ulang oleh anggota kelompok** (termasuk lulus seluruh 36 *unit test* / 45 *subtest* serta eksekusi ulang *notebook* dari awal sampai akhir).
- **Verifikasi Data & Angka Evaluasi:** Seluruh metrik, tabel, grafik, dan klaim hasil eksperimen (reduksi evaluasi premis 84,81%, *order-invariance* 100% pada 576 konflik, *rule coverage* 80,00%, kesesuaian deskriptif 90,22%, dan *speedup* *Memoized BC*) berasal langsung dari keluaran eksekusi program nyata pada dataset UCI Nursery dan telah diperiksa ulang oleh anggota kelompok—bukan hasil karangan AI.
- **Integritas & Pemahaman:** Seluruh anggota kelompok bertanggung jawab penuh atas keaslian, ketepatan, dan isi proyek ini, serta memahami cara kerja kode, inferensi logis, dan interpretasi hasil yang disajikan.
