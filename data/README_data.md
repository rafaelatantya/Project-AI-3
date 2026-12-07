# Dokumentasi Sumber Data, Audit Atribut, & Representasi Fakta — UCI Nursery

## 1. Identitas & Sitasi Resmi Sumber Data
- **Nama Dataset:** Nursery Database
- **Pembuat Asli:** Vladislav Rajkovič dkk. (13 pakar domain, dikembangkan untuk sistem pendukung keputusan **DEX**)
- **Donor ke UCI Repository:** Marko Bohanec & Blaž Zupan (Juni 1997)
- **Tautan Halaman UCI:** https://archive.ics.uci.edu/dataset/76/nursery
- **Tautan Unduh Langsung (ZIP):** https://archive.ics.uci.edu/static/public/76/nursery.zip
- **DOI:** https://doi.org/10.24432/C5P88W
- **Lisensi & Ketentuan Pemanfaatan:** CC BY 4.0 (UCI Machine Learning Repository). Pada proyek akhir KOM1327 ini:
  - Dataset **hanya digunakan untuk tujuan akademik**.
  - Aturan sistem pakar (`R1`–`R15`) merupakan **prototipe akademik mahasiswa** yang diekstrak secara *offline* dengan bantuan Decision Tree ID3 (Quinlan, 1987), **bukan** aturan kebijakan resmi pemerintah/sekolah maupun aturan asli dataset.
  - Perbandingan output dengan label dataset hanya berfungsi sebagai analisis deskriptif perilaku dan cakupan aturan, **tidak** diklaim sebagai validasi aturan kebijakan asli.

### Sitasi Akademik Terkait
- Bohanec, M., & Zupan, B. (1997). *Nursery* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5P88W
- Olave, M., Rajkovič, V., & Bohanec, M. (1989). An application for admission in public school systems. In *Expert systems in public administration* (pp. 145–160). Elsevier Science Publishers.
- Bohanec, M., & Rajkovič, V. (1990). DEX: An expert system shell for decision support. *Sistemica*, 1(1), 145–157.

---

## 2. Daftar Berkas di Folder `data/`
| Berkas | Deskripsi |
| :--- | :--- |
| `nursery.data` | Data mentah berformat CSV tanpa header (**12.960 baris valid** + 1 baris kosong di akhir). |
| `nursery.names` | Dokumentasi asli UCI mengenai struktur hierarki DEX, deskripsi atribut, dan distribusi kelas. |
| `nursery.c45-names` | Daftar nilai kelas dan domain atribut dalam format C4.5. |
| `README_data.md` | Dokumentasi sumber data, hasil audit atribut, skema normalisasi, dan format representasi fakta. |

---

## 3. Spesifikasi 8 Atribut & Pemakaian pada Prototipe

| No | Atribut | Kardinalitas | Nilai Domain Valid (Kanonik) | Dipakai di Aturan `R1`–`R15`? | Catatan Peran & Etika |
| :---: | :--- | :---: | :--- | :---: | :--- |
| 1 | `parents` | 3 | `usual`, `pretentious`, `great_pret` | **Tidak** | Dikecualikan di Tree B (*Fairness-Aware*) untuk memitigasi bias status/prestise pekerjaan orang tua. |
| 2 | `has_nurs` | 5 | `proper`, `less_proper`, `improper`, `critical`, `very_crit` | **Ya** (`R4`, `R5`) | Level-1 split ID3 (`IG=0,2944`); `proper` $\equiv$ `less_proper` (100% ekuivalen). |
| 3 | `form` | 4 | `complete`, `completed`, `incomplete`, `foster` | Tidak | IG sangat rendah (`0,0053`); tidak masuk 3 lapis split utama. |
| 4 | `children` | 4 | `1`, `2`, `3`, `more` | Tidak | IG sangat rendah (`0,0117`); tidak masuk 3 lapis split utama. |
| 5 | `housing` | 3 | `convenient`, `less_conv`, `critical` | **Ya** (`R7`, `R8`) | Split pembeda kondisi tempat tinggal pada cabang `recommend` vs `priority`. |
| 6 | `finance` | 2 | `convenient`, `inconv` | **Ya** (`R7`, `R8`) | Split pembeda kestabilan finansial bersama `housing`. |
| 7 | `social` | 3 | `nonprob`, `slightly_prob`, `problematic` | **Ya** (`R6`, `R11`, `R14`) | Level-2 split ID3; `nonprob` $\equiv$ `slightly_prob` (100% ekuivalen). |
| 8 | `health` | 3 | `recommended`, `priority`, `not_recom` | **Ya** (`R1`, `R2`, `R3`) | Root split ID3 (`IG=0,9588`) & syarat veto mutlak `not_recom`. |

---

## 4. Ringkasan Hasil Audit & Langkah Pra-pemrosesan (`src/data_prep.py`)
1. **Kelengkapan Ruang Keadaan:** Tepat **12.960 baris** tanpa *missing values* dan tanpa duplikat fitur ($3 \times 5 \times 4 \times 4 \times 3 \times 2 \times 3 \times 3 = 12.960$).
2. **Pembersihan Baris Kosong:** Baris ke-12.961 di akhir `nursery.data` adalah baris kosong (*trailing newline*) dan otomatis dilewati (`skip_blank_lines=True`).
3. **Normalisasi Inkonsistensi String (`non-prob` vs `nonprob`):** Di `nursery.names` tertulis `non-prob`, namun di `nursery.data` dan `nursery.c45-names` tertulis `nonprob`. Fungsi `normalize_record()` memetakan `"non-prob"` $\rightarrow$ `"nonprob"` secara otomatis.
4. **Penyederhanaan Label Target (`label_original` $\rightarrow$ `label_4class`):**
   - Distribusi 5 kelas asli: `not_recom` (4.320 / 33,33%), `priority` (4.266 / 32,92%), `spec_prior` (4.044 / 31,20%), `very_recom` (328 / 2,53%), `recommend` (2 / 0,015%).
   - Penggabungan `recommend` + `very_recom` $\rightarrow$ `recommend` (330 / 2,55%) agar bermakna pada prototipe 15 aturan.
5. **Verifikasi Veto & Ekuivalensi:**
   - **Veto `health=not_recom`:** 4.320 dari 4.320 instansi (**100%**) berlabel `not_recom`.
   - **Ekuivalensi Distribusi (pada `health != not_recom`):** `has_nurs(proper)` $\equiv$ `has_nurs(less_proper)` dan `social(nonprob)` $\equiv$ `social(slightly_prob)` terbukti **100% identik**.

---

## 5. Spesifikasi Konversi ke Representasi Fakta Input (*Fact Encoder*)
Setiap baris/kamus atribut dikonversi melalui `encode_row_to_facts()` menjadi himpunan fakta predikat berformat `atribut(nilai)` (tanpa atribut `parents` secara default untuk menjaga keadilan model):

- **Contoh 1 — Data Lengkap (Baris 0 `nursery.data`):**
  - *Raw:* `parents=usual, has_nurs=proper, form=complete, children=1, housing=convenient, finance=convenient, social=nonprob, health=recommended`
  - *Encoded (`include_parents=False`):*  
    `["has_nurs(proper)", "form(complete)", "children(1)", "housing(convenient)", "finance(convenient)", "social(nonprob)", "health(recommended)"]`
- **Contoh 2 — Data Parsial / Tidak Lengkap (`TC-07`):**
  - *Raw:* `{"housing": "critical", "finance": "inconv", "social": "problematic"}`
  - *Encoded:*  
    `["housing(critical)", "finance(inconv)", "social(problematic)"]`
- **Opsi Timestamp (`include_timestamps=True`):** Mengembalikan `dict[str, int]` dengan urutan masuk fakta untuk mendukung kriteria *Recency (LEX)* pada modul *Working Memory*.

---

## 6. Cara Menjalankan Skrip Persiapan, Audit, & Pengujian
Jalankan dari root direktori proyek:

```bash
# 1. Jalankan modul persiapan data, audit lengkap, dan verifikasi 7 kasus uji
python -m src.data_prep

# 2. Jalankan seluruh unit test otomatis pipeline data
python -m unittest discover -s tests -v
```
