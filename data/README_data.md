# Dokumentasi Sumber Data, Audit Atribut, & Representasi Fakta — UCI Nursery

## 1. Identitas & Sitasi Resmi Sumber Data

- **Nama dataset:** Nursery Database.
- **Pencipta:** Vladislav Rajkovic; [nursery.names](nursery.names) menyebut Vladislav Rajkovic dkk. (13 pakar).
- **Donor:** Marko Bohanec dan Blaz Zupan, sesuai bagian Sources pada [nursery.names](nursery.names).
- **Halaman resmi:** [UCI Nursery](https://archive.ics.uci.edu/dataset/76/nursery).
- **Unduhan resmi:** [nursery.zip](https://archive.ics.uci.edu/static/public/76/nursery.zip).
- **DOI:** [10.24432/C5P88W](https://doi.org/10.24432/C5P88W).
- **Lisensi:** CC BY 4.0 menurut halaman UCI; atribusi sumber diperlukan.
- **Tanggal verifikasi sumber dan berkas lokal:** 8 Desember 2026 (Asia/Jakarta). Tanggal pengunduhan berkas lokal tidak diketahui.

### Tahun penciptaan, donasi, dan sitasi

| Informasi | Keterangan terverifikasi |
| :--- | :--- |
| Latar pengembangan | Model keputusan dipakai pada era 1980-an; tahun penciptaan tepat tidak dipastikan oleh sumber yang diperiksa. |
| Tahun sitasi resmi | **1989**, mengikuti sitasi yang ditampilkan halaman UCI; bukan tanggal unduh atau donasi. |
| Donasi | Halaman UCI menampilkan **31 Mei 1997**; `nursery.names` mencatat **Juni 1997**. Perbedaan ini dicatat tanpa menyimpulkan penyebabnya. |

Sitasi dataset yang ditampilkan [UCI](https://archive.ics.uci.edu/dataset/76/nursery) saat verifikasi:

> Rajkovic, V. (1989). *Nursery* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5P88W.

Bohanec dan Zupan dicatat sebagai donor, bukan pengganti pencipta pada sitasi resmi tersebut. Referensi konteks yang tetap relevan dari dokumentasi asli:

- Olave, M., Rajkovič, V., & Bohanec, M. (1989). An application for admission in public school systems. In *Expert systems in public administration* (pp. 145–160). Elsevier Science Publishers.
- Bohanec, M., & Rajkovič, V. (1990). DEX: An expert system shell for decision support. *Sistemica*, 1(1), 145–157.

Pada proyek KOM1327, dataset hanya digunakan untuk tujuan akademik. Aturan R1–R15 adalah prototipe mahasiswa, bukan kebijakan resmi atau aturan asli yang diberikan dataset. Perbandingan dengan label adalah analisis deskriptif, bukan validasi kebijakan penerimaan. Sistem tidak digunakan untuk keputusan penerimaan anak di dunia nyata. Dokumen ini tidak mengubah desain aturan; justifikasinya tetap dikoordinasikan dengan anggota A.

## 2. Daftar Berkas di Folder `data/`

| Berkas | Deskripsi |
| :--- | :--- |
| [nursery.data](nursery.data) | CSV tanpa header: 12.960 baris data dan satu baris kosong tambahan di akhir. |
| [nursery.names](nursery.names) | Dokumentasi asli: sumber, hierarki DEX, atribut, dan distribusi kelas. |
| [nursery.c45-names](nursery.c45-names) | Lima kelas dan domain fitur dalam format C4.5. |
| [README_data.md](README_data.md) | Sumber, preprocessing, hasil audit, dan kontrak encoder saat ini. |

SHA-256 byte berkas `nursery.data` yang diperiksa:

```text
8e0389c3dd37590248a921c2726d869ee96b817761a35eb8416afa24f31f931d
```

Checksum ini mengidentifikasi berkas lokal yang diaudit, bukan klaim bahwa unduhan terbaru telah dibandingkan byte demi byte.

## 3. Spesifikasi 8 Atribut & Pemakaian pada Prototipe

Semua fitur bersifat kategorikal, termasuk `children` yang disimpan sebagai string.

| No | Atribut | Kardinalitas | Domain kanonik | Pemakaian dalam KB saat ini |
| :---: | :--- | :---: | :--- | :--- |
| 1 | `parents` | 3 | `usual`, `pretentious`, `great_pret` | Tidak; dikeluarkan dari fakta default sesuai rancangan mitigasi bias proyek. |
| 2 | `has_nurs` | 5 | `proper`, `less_proper`, `improper`, `critical`, `very_crit` | R4, R5. Batas kesamaan dua nilainya dijelaskan pada audit berpasangan. |
| 3 | `form` | 4 | `complete`, `completed`, `incomplete`, `foster` | Tidak digunakan oleh aturan saat ini; tetap di-encode. |
| 4 | `children` | 4 | `1`, `2`, `3`, `more` | Tidak digunakan oleh aturan saat ini; tetap di-encode. |
| 5 | `housing` | 3 | `convenient`, `less_conv`, `critical` | R7, R8. |
| 6 | `finance` | 2 | `convenient`, `inconv` | R7, R8. |
| 7 | `social` | 3 | `nonprob`, `slightly_prob`, `problematic` | R6, R11, R14. |
| 8 | `health` | 3 | `recommended`, `priority`, `not_recom` | R1, R2, R3. |

Domain diperiksa terhadap dokumentasi asli dan data aktual. `nursery.names` menulis `non-prob`, sedangkan `nursery.c45-names` dan data aktual memakai `nonprob`; bentuk terakhir menjadi kanonik. Rujukan pemakaian aturan mengikuti [kode KB](../src/knowledge_base.py), bukan klaim baru tentang validitas kebijakan.

Catatan analisis ID3 yang sudah tersedia tetap berlaku: IG `health` pada seluruh data adalah 0,9588; IG `has_nurs` pada subset `health != not_recom` adalah 0,2944; IG `form` dan `children` pada seluruh data masing-masing 0,0053 dan 0,0117. Angka tersebut diperiksa ulang menggunakan [modul ID3 yang sudah ada](../src/dt_rule_extraction.py). Rancangan akuisisi aturan berbasis ID3 tetap mengikuti [dokumen metode proyek](../docs/progress_report_problem_dan_metode.md); dokumentasi data ini tidak mengubahnya.

## 4. Ringkasan Hasil Audit & Langkah Pra-pemrosesan

Implementasi berada di [src/data_prep.py](../src/data_prep.py).

### 4.1 Struktur CSV dan urutan preprocessing

1. `load_nursery_dataset(data_path="data/nursery.data", auto_download=False)` memakai berkas lokal. Jika tidak tersedia, fungsi menyediakan opsi unduh otomatis; opsi tersebut menulis berkas dan tidak dijalankan pada verifikasi dokumentasi ini.
2. Sebelum Pandas membaca data, `csv.reader` memeriksa setiap record nonkosong: wajib tepat **sembilan field**, yaitu delapan fitur dan `label_original`. Baris kosong/whitespace dilewati. Kurang/lebih field menghasilkan `ValueError` dengan path, nomor baris awal record, jumlah yang diharapkan, dan jumlah aktual. Pemeriksaan dilakukan sebelum Pandas dapat memakai field berlebih sebagai indeks implisit.
3. Pandas membaca nilai sebagai string; whitespace di tepi setiap nilai dipangkas dan alias `social: non-prob -> nonprob` dinormalisasi. Nama/nilai atribut tidak otomatis diubah menjadi huruf kecil.
4. Baris yang seluruh field-nya kosong dibuang. Pada baris data lainnya, nilai fitur dan label asli wajib berada dalam domain sah; field kosong atau penanda missing tidak diimputasi dan ditolak oleh validasi domain.
5. Label asli dipertahankan dan kolom `label_4class` ditambahkan. Hasil akhir memiliki **sepuluh kolom**, bukan sepuluh field dalam CSV mentah.

Perilaku missing pada loader dataset berbeda dari encoder input kasus: encoder mendukung fakta parsial dengan melewati missing, sebagaimana Bagian 5.

### 4.2 Label asli dan pemetaan empat kelas

Pemetaan yang sudah ditetapkan proyek menggabungkan `very_recom -> recommend`; label lainnya tetap. Pemetaan ini tidak diubah dalam tahap dokumentasi.

| Label | Jumlah asli (5 kelas) | Jumlah setelah pemetaan (4 kelas) |
| :--- | ---: | ---: |
| `not_recom` | 4.320 | 4.320 |
| `priority` | 4.266 | 4.266 |
| `spec_prior` | 4.044 | 4.044 |
| `very_recom` | 328 | Digabung ke `recommend` |
| `recommend` | 2 | 330 |
| **Total** | **12.960** | **12.960** |

`undecided` bukan label asli atau hasil pemetaan dataset; status tersebut terkait rancangan inferensi.

### 4.3 Kualitas data dan kelengkapan Kartesian

Audit aktual pada 8 Desember 2026 menghasilkan:

| Indikator | Hasil |
| :--- | ---: |
| Baris valid / kolom DataFrame | 12.960 / 10 |
| Missing values seluruh kolom | 0 |
| Nilai fitur di luar domain | Tidak ditemukan |
| Duplikat kombinasi delapan fitur | 0 |
| Kombinasi fitur unik / ukuran Kartesian yang diharapkan | 12.960 / 12.960 |
| `is_complete_cartesian` | `True` |
| `health=not_recom` dengan label asli `not_recom` | 4.320 dari 4.320 |

Ukuran ruang fitur adalah `3 × 5 × 4 × 4 × 3 × 2 × 3 × 3 = 12.960`. Indikator Kartesian mensyaratkan jumlah baris dan kombinasi unik sama dengan ukuran tersebut, **serta semua nilai fitur legal**. Legalitas menjadikan himpunan kombinasi sebagai subset ruang Kartesian; ukuran unik yang sama membuktikan seluruh ruang tercakup. Kesamaan jumlah baris dan jumlah unik membuktikan tidak ada duplikasi. Nilai ilegal/missing, kombinasi hilang, atau duplikat menyebabkan indikator gagal.

Indikator ini hanya menyatakan kelengkapan ruang **fitur**, bukan validitas atau kebenaran label. Loader memvalidasi domain label secara terpisah.

Pelaporan nilai ilegal menggunakan `sorted(..., key=str)` agar string, angka, `None`, `NaN`, dan `pd.NA` dapat diurutkan bersama tanpa `TypeError`. Representasi string hanya digunakan sebagai kunci pengurutan; nilai dan tipe aslinya tetap dipertahankan dalam `invalid_values_per_column`. Missing value tidak dibuang dari daftar nilai ilegal dan tetap dihitung pada indikator missing yang sesuai.

### 4.4 Histogram dan audit ekuivalensi berpasangan

Key lama `equivalence_checks` membandingkan histogram `label_4class`. Distribusi identik belum membuktikan label yang sama untuk setiap kasus: menukar label antarkasus dapat mempertahankan histogram.

Key baru `paired_equivalence_checks` mencocokkan dua nilai atribut berdasarkan **seluruh tujuh atribut lain yang identik**, menggunakan dictionary berkunci gabungan. Urutan dan indeks baris tidak menentukan pasangan. Jumlah pasangan yang diharapkan dihitung dari domain, sehingga hilangnya satu maupun kedua sisi terdeteksi. Duplikat kandidat dianggap ambigu meskipun labelnya sama.

Cakupan tetap **`health != not_recom`**, mengikuti audit lama dan memisahkan cabang veto kesehatan. Hasil berikut tidak digeneralisasi ke cakupan atau data lain.

| Perbandingan | Label | Diharapkan | Dibandingkan | Sama | Berbeda | Kesamaan |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `proper` vs `less_proper` | `label_original` | 1.728 | 1.728 | 1.726 | 2 | 99,8843% |
| `proper` vs `less_proper` | `label_4class` | 1.728 | 1.728 | 1.728 | 0 | 100% |
| `nonprob` vs `slightly_prob` | `label_original` | 2.880 | 2.880 | 2.880 | 0 | 100% |
| `nonprob` vs `slightly_prob` | `label_4class` | 2.880 | 2.880 | 2.880 | 0 | 100% |

Seluruh perbandingan di atas memiliki nol pasangan hilang, ambigu, label tidak tersedia, dan baris kandidat fitur ilegal yang dikeluarkan.

Dua perbedaan label asli pada `has_nurs` memiliki atribut bersama `parents=usual, form=complete, children=1, housing=convenient, finance=convenient, health=recommended`:

| Nilai `social` bersama | Label saat `proper` | Label saat `less_proper` | Label empat kelas keduanya |
| :--- | :--- | :--- | :--- |
| `nonprob` | `recommend` | `very_recom` | `recommend` |
| `slightly_prob` | `recommend` | `very_recom` | `recommend` |

Karena itu, `proper` dan `less_proper` tidak identik pada label asli, tetapi identik pada label empat kelas dalam cakupan yang diuji. Implikasi terhadap justifikasi aturan perlu dikoordinasikan dengan A.

Audit melaporkan `expected_pairs`, `compared_pairs`, `missing_pairs`, `ambiguous_pairs`, `excluded_invalid_feature_rows`, serta `label_results` terpisah untuk kedua label. Hasil label mencakup jumlah sama/berbeda, `unavailable_label_pairs`, `agreement_pct`, `is_fully_equivalent`, dan contoh perbedaan. Contoh missing/ambigu/perbedaan dibatasi lima masing-masing; penghitung tetap mencakup seluruh kasus.

Persentase adalah `100 × same_pairs / (same_pairs + different_pairs)`; label kosong/ilegal dikeluarkan dari penyebut. Jika tidak ada label yang dapat dibandingkan, persentasenya `None`. Kesamaan 100% pada sebagian pasangan tidak cukup untuk ekuivalensi penuh: seluruh pasangan harus tersedia, tidak ambigu, berlabel sah dan sama, tanpa kandidat fitur ilegal yang dikeluarkan. Penghitung missing dan ambigu dapat tumpang tindih pada kunci yang sama.

## 5. Spesifikasi Konversi ke Representasi Fakta Input (*Fact Encoder*)

### 5.1 Fungsi, parameter, dan tipe

| Fungsi | Input dan parameter | Output |
| :--- | :--- | :--- |
| `normalize_record(record, strict=True)` | Anotasi `Mapping[str, Any]`; implementasi juga menerima `pd.Series` dengan nama fitur unik. | `dict[str, str]` berisi fitur tersedia setelah normalisasi. |
| `encode_row_to_facts(row, include_parents=False, include_timestamps=False, strict=True)` | Mapping atau `pd.Series`. | `list[str]`; jika timestamp aktif, `dict[str, int]`. |
| `decode_fact(fact)` | String fakta. | `tuple[str, str]`: nama predikat dan nilai. |
| `encode_dataframe_to_facts(df, include_parents=False, strict=True)` | DataFrame yang memuat seluruh delapan kolom fitur. | `list[list[str]]` mengikuti urutan baris, tanpa indeks asal. |

Nama dan urutan fitur mengikuti `FEATURE_COLUMNS`. Fakta default berupa **list**, bukan objek set Python. Baris lengkap menghasilkan tujuh fakta tanpa `parents`; `include_parents=True` menghasilkan delapan. `form` dan `children` tetap di-encode meskipun tidak digunakan KB saat ini.

### 5.2 Perilaku dan batas kontrak

- Input parsial per baris menghasilkan fakta yang tersedia saja. Input kosong menghasilkan `{}` pada normalisasi, `[]` pada encoding biasa, atau `{}` pada encoding timestamp.
- `None`, `NaN`, `pd.NA`, string kosong/whitespace, serta string `nan`, `none`, `null`, dan `?` (tanpa membedakan kapital untuk penanda missing) dilewati. Tidak ada imputasi.
- Nilai scalar diubah menjadi string, whitespace tepi dibuang, dan alias `non-prob -> nonprob` diterapkan. Nama atribut dan nilai domain bersifat case-sensitive.
- `strict=True` memvalidasi domain nilai fitur yang dikenal; tidak mewajibkan semua fitur atau menolak nama asing. `strict=False` melewati validasi domain, tetapi tetap menerapkan normalisasi dan pemeriksaan duplikat. Hasil mode ini belum dijamin sah untuk decoder/inferensi.
- Nama fitur duplikat pada indeks Series atau kolom DataFrame ditolak dengan `ValueError` yang menyebut nama fitur, sebelum konversi dictionary. Penolakan berlaku untuk nilai sama/berbeda dan kedua mode strict, termasuk `parents` yang dikeluarkan dari output.
- Nama atribut asing/salah ketik dan label target `label_original`/`label_4class` diabaikan. Label tidak menjadi fakta atau keputusan. Duplikat nama nonfitur tidak ikut ditolak.
- `parents` tetap dinormalisasi/divalidasi sebelum dikeluarkan. Karena itu, nilai parents ilegal tetap menyebabkan error pada mode strict meskipun `include_parents=False`.
- Batch tetap membutuhkan delapan kolom, termasuk `parents` meskipun tidak disertakan. Kolom fitur hilang menghasilkan `KeyError`; kolom tersedia dengan nilai missing boleh menghasilkan fakta parsial. Batch kosong dengan skema delapan fitur menghasilkan `[]`.
- Decoder hanya memvalidasi **sintaks**, bukan domain atau kebenaran fakta. Nama predikat mengikuti pola `[a-z_]+` dan nilai mengikuti `[a-z0-9_]+`, diapit tanda kurung literal seperti `health(priority)`. Spasi tepi seluruh string dibuang; spasi internal, nilai kosong, tanda hubung, atau teks tambahan tidak diterima. Alias tidak dinormalisasi oleh decoder.
- Timestamp adalah nomor urut encoding mulai nol per record berdasarkan urutan skema fitur, bukan waktu observasi atau kedatangan fakta. Urutan key input tidak mengubahnya; penyertaan parents menggeser nomor berikutnya. Batch tidak menyediakan parameter timestamp.
- Kompatibilitas nama fakta dengan premis KB telah diperiksa, tetapi kompatibilitas dengan mesin inferensi **belum terverifikasi end-to-end** karena implementasi C belum tersedia pada pemeriksaan ini.

### 5.3 Contoh penggunaan

Jalankan dari root repository. Contoh berikut sesuai implementasi saat verifikasi:

```python
import pandas as pd
from src.data_prep import (
    FEATURE_COLUMNS, load_nursery_dataset, normalize_record,
    encode_row_to_facts, decode_fact, encode_dataframe_to_facts,
)

df = load_nursery_dataset("data/nursery.data")
assert df.shape == (12960, 10)

assert normalize_record({"social": " non-prob ", "health": None}) == {"social": "nonprob"}
assert encode_row_to_facts({}) == []
assert encode_row_to_facts(
    {"housing": "critical", "finance": "inconv", "social": "problematic"}
) == ["housing(critical)", "finance(inconv)", "social(problematic)"]

assert encode_row_to_facts(df.iloc[0]) == [
    "has_nurs(proper)", "form(complete)", "children(1)",
    "housing(convenient)", "finance(convenient)", "social(nonprob)",
    "health(recommended)",
]
assert len(encode_row_to_facts(df.iloc[0], include_parents=True)) == 8
assert encode_row_to_facts(
    {"health": "recommended", "finance": "inconv"}, include_timestamps=True
) == {"finance(inconv)": 0, "health(recommended)": 1}

assert encode_row_to_facts(
    {"health": "recommended", "label_original": "spec_prior", "label_4class": "priority"}
) == ["health(recommended)"]
assert encode_row_to_facts({"heath": "recommended"}) == []
assert encode_row_to_facts({"health": "invalid"}, strict=False) == ["health(invalid)"]
assert decode_fact(" health(invalid) ") == ("health", "invalid")
assert decode_fact("status_kesehatan(layak)") == ("status_kesehatan", "layak")

batch = encode_dataframe_to_facts(df.head(2))
assert len(batch) == 2 and all(len(facts) == 7 for facts in batch)
partial_batch = pd.DataFrame([{"health": "recommended"}], columns=FEATURE_COLUMNS)
assert encode_dataframe_to_facts(partial_batch) == [["health(recommended)"]]

try:
    encode_row_to_facts(pd.Series(["recommended", "not_recom"], index=["health", "health"]))
except ValueError as error:
    assert "health" in str(error)
else:
    raise AssertionError("Fitur duplikat seharusnya ditolak")
```

## 6. Cara Menjalankan Skrip Persiapan, Audit, & Pengujian

Jalankan dari root repository dengan dependensi pada [requirements.txt](../requirements.txt):

```bash
# Ringkasan data dan spesifikasi tujuh kasus uji; bukan eksekusi mesin inferensi.
MPLBACKEND=Agg python3 -B -m src.data_prep

# Seluruh unit test data preparation, audit, encoder, ID3, dan KB.
MPLBACKEND=Agg python3 -B -m unittest discover -s tests -v

# Pemeriksaan whitespace diff.
git diff --check
```

CLI merangkum audit lama; untuk membaca hasil audit berpasangan dan mengulang round-trip penuh, gunakan:

```python
import hashlib
from pathlib import Path
from src.data_prep import (
    FEATURE_COLUMNS, load_nursery_dataset, audit_nursery_dataset,
    encode_dataframe_to_facts, decode_fact,
)

path = Path("data/nursery.data")
df = load_nursery_dataset(path)
print(hashlib.sha256(path.read_bytes()).hexdigest())
print(audit_nursery_dataset(df)["paired_equivalence_checks"])

for include_parents in (False, True):
    columns = [c for c in FEATURE_COLUMNS if include_parents or c != "parents"]
    encoded = encode_dataframe_to_facts(df, include_parents=include_parents)
    decoded = [dict(map(decode_fact, facts)) for facts in encoded]
    assert len(encoded) == 12960
    assert all(len(facts) == len(columns) for facts in encoded)
    assert decoded == df[columns].to_dict(orient="records")
    assert all(set(record) <= set(columns) for record in decoded)
```

### Hasil verifikasi aktual, 8 Desember 2026

Lingkungan pemeriksaan: Python 3.13.5 dan Pandas 3.1.1. Seluruh **32 unit test lulus** (`Ran 32 tests; OK`), dan `git diff --check` lulus. Kedua blok contoh Python di dokumen ini juga dieksekusi tanpa GUI.

Regression test tahap 7.1 menambahkan lima subkasus: string ilegal bersama `None`, `NaN`, `pd.NA`, angka ilegal, dan beberapa tipe sekaligus. Assertion memeriksa pelestarian nilai/tipe, jumlah missing, `is_complete_cartesian=False`, ketersediaan audit berpasangan, dan penolakan ekuivalensi penuh pada pasangan terdampak. `NaN` diperiksa dengan `pd.isna()`, bukan equality biasa. Perbandingan seluruh laporan audit dataset asli sebelum dan sesudah perbaikan menghasilkan laporan identik; distribusi label, hasil audit berpasangan, encoding, round-trip, dan SHA-256 tetap sama.

| Konfigurasi encoding seluruh dataset | Baris | Fakta per baris | Round-trip terhadap fitur sumber | Kebocoran label |
| :--- | ---: | ---: | :--- | :--- |
| `include_parents=False` | 12.960 | 7 | Seluruhnya cocok pada tujuh fitur | Tidak ditemukan |
| `include_parents=True` | 12.960 | 8 | Seluruhnya cocok pada delapan fitur | Tidak ditemukan |

Dataset tidak diubah. Pemeriksaan ini tidak menjalankan PDFKit, GUI, `plt.show()`, atau notebook penuh.

### Koordinasi dan atribusi kontribusi

- **Anggota A:** penyelarasan sitasi pada dokumen lain dan pembatasan klaim ekuivalensi/justifikasi aturan berdasarkan skema label serta cakupan yang diuji.
- **Anggota C:** bentuk input Working Memory, kebijakan atribut asing, batch parsial, pemakaian mode non-strict, validasi domain decoder, dan semantik recency perlu dikonfirmasi sebelum kontrak diubah.
- Keberadaan implementasi awal di repository bukan bukti kontribusi pribadi anggota B. Log kontribusi harus mencatat pekerjaan aktual beserta bukti peninjauan/perubahan, tanpa mengatribusikan pekerjaan awal teman kepada B.
