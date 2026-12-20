# Tekla Downgrader — Mimari ve Teknik Tasarım

Bu belge, **Tekla Downgrader** uygulamasının katman yapısını, ikili Tekla veritabanı (`.db1`, `xslib.db1`, `.db2`) çözümleme motorunu (`table_type_id` yaklaşımı) ve **Safe Explode** (güvenli makro patlatma) akışını kaynak kod (`src/tekla_downgrader/`) üzerinden özetler.

---

## 1. Katman Mimarisi

```text
app.py
 └── tekla_downgrader.app_main()
      ├── main_window.py        # 760x560 PySide6 (Qt 6) ana pencere
      │    ├── theme.py         # Renk değişkenleri, QSS stili, satır içi SVG ikonlar
      │    ├── widgets/
      │    │    ├── drop_card.py    # Boş sürükle-bırak ve model özeti kartı
      │    │    ├── toggle.py       # Animasyonlu pill toggle
      │    │    └── log_drawer.py   # Sağdan açılan günlük çekmecesi
      │    └── worker.py        # ScanWorker & ConvertWorker (QThread)
      └── engine.py             # Saf Python (Qt bağımsız) ikili dönüştürme motoru
           └── v19_components.py    # Tekla 19.0 bileşen ID (722) ve plugin (384) kayıtları
```

- **Arayüz / Motor Ayrımı:** `engine.py` yalnızca Python standart kütüphanesini (`gzip`, `struct`, `uuid`, `shutil`, `re` vb.) kullanır; PySide6'ya bağımlı değildir. Bu sayede birim testleri (`tests/test_engine.py`) başsız (headless) ortamlarda hızlıca çalışır.
- **Tepkisel İş Parçacıkları:** Model ön taraması (`ScanWorker` → `inspect_model_folder`) ve tam dönüşüm (`ConvertWorker` → `downgrade_model_folder`) ayrı `QThread` işçilerinde çalışır; ilerleme (`progress_cb`) ve günlük satırları (`log_cb`) Qt sinyalleriyle ana pencereye iletilir.

---

## 2. Dönüşüm Boru Hattı (`downgrade_model_folder`)

```mermaid
flowchart LR
    A["Kaynak Model (.db1 / .db2 / xslib.db1)"] --> B["Gzip Acma & Baslik Analizi"]
    B --> C["parse_db_tables (0xdbc0ce66)"]
    C --> D["resolve_source_tables (table_type_id)"]
    D --> E["Aktif Satir Filtresi (flag == 4)"]
    E --> F["Safe Explode & Nesne Göçü"]
    F --> G["Domain Baslik & v19 Sema Yazimi"]
    G --> H["Tekla 19.0 Modeli (DB v7.82)"]
```

`downgrade_model_folder()` kaynak klasöre hiçbir zaman yazmaz (salt okunur). Hedef klasörün kaynakla aynı veya alt klasörü olmasını engelledikten sonra sırasıyla şu dosyaları üretir:

1. **`<model>.db1`** → `convert_db1_or_xslib(..., is_xslib=False)` ile Tekla 19.0 (`DB1_SCHEMA`, 228 tablo, `DB v7.82`) formatına dönüştürülür.
2. **`<model>.db2`** → `convert_db2()` ile numaralandırma tablosu dönüştürülür. Başlık uzunluğu sabit değil, `b'\xa8\x96\x98\x00'` işaretçisi aranarak dinamik bulunur (`12B` eski başlık veya `49B+` GUID'li modern başlık); satır boyutu `80B` → `76B` olarak indirgenir.
3. **`xslib.db1` & `xslib.db2`** → Özel bileşen (Custom Component) kütüphanesi `convert_db1_or_xslib(..., is_xslib=True)` ile `XSLIB_SCHEMA` (198 tablo) yapısına dönüştürülür.
4. **`environment.db` & `options_model.db`** → `convert_environment_db()` ve `convert_options_db()` ile v19 yapısına çekilir; isteğe bağlı olarak `XS_UNITDECIMALS_*` ondalık sıfırları ve `XS_PLATE_NAME` (`BL` → `PL`) ayarları onarılır.
5. **`db.idrm`, `xslib.idrm`, `TeklaStructuresModel.xml`, `xs_user.*`** → `update_idrm_maxid()` ile ID aralık eşleyicileri güncellenir, v19 `TeklaStructuresModel.xml` yazılır, `xs_user.*` dosyalarındaki UUID tabanlı `VIEW` referansları sayısal v19 görünüm ID'lerine çevrilir ve boş `drawings/` klasörü oluşturulur.

---

## 3. İkili `.db1` / `xslib.db1` Biçimi ve Dinamik `table_type_id` Çözümleme

### 3.1. Dosya ve Tablo Çerçevesi (`parse_db_tables`)
Tekla `.db1` ve `xslib.db1` dosyaları gzip (`\x1f\x8b`) ile sıkıştırılmış ikili akışlardır (`read_gzip_or_raw` / `write_gzip`). Açılmış içerik şu yapıdadır:

- **Üst Başlık (`header`):** Sürüm dizgesi (`Xsteel\x85 9.66 ...` veya `Xsteel\x81 7.82`), ardından domain başlığı (`\xbc\xc0\xce\xdb`). `_normalize_domain_header()` modern sürümlerdeki ekstra hizalama/aktif domain tamsayılarını temizleyerek Tekla 19.0'ın beklediği `u[3] == 13`, `4096` sayfa boyutu ve `(5, cnt)` blok tablosuna normalize eder.
- **Tablo Blokları:** Her tablo 4-baytlık `0xdbc0ce66` (`b'\x66\xc0\xce\xdb'`) imzasıyla başlar:
  - `v1` (`uint32`): tek satırın bayt cinsinden veri (payload) boyutu
  - `v2` (`uint32`) ve `arr` (`v2 × uint32`): tablo dizi meta verileri
  - **Satırlar:** `0x00` sonlandırıcısına kadar ardışık `(flag: 1B, payload: v1 B, ev: 8B)` kayıtları. `flag == 4` (`0x04`) aktif satır, `flag == 12` (`0x0c`) silinmiş oturum satırıdır (`_active_rows`).
  - **Kuyruk (`trailer`):** `0x00` sonrası bir sonraki `0xdbc0ce66` imzasına kadar olan baytlar.

### 3.2. Sürümden Bağımsız Tablo Eşleme (`TABLE_TYPE_IDS`)
Tekla yeni bir sürümde bir tablonun şemasını genişlettiğinde eski yuvayı emekli eder ve dosyanın sonuna yeni tablo ekler; bu da tüm tablo indekslerinin sürümden sürüme kaymasına yol açar.

Tekla Downgrader bu sorunu sabit indeks yerine **kalıcı 4-baytlık `table_type_id`** değerleriyle çözer:

- Her tablonun kalıcı kimliği, **bir önceki tablonun `trailer` alanının son 4 baytında** (`tables[i - 1]['trailer'][-4:]`) yer alır.
- `index_tables_by_type_id(tables)` bu kuyruk imzalarını `{table_type_id: index}` sözlüğüne çıkarır.
- `resolve_source_tables(tables, is_xslib)` ise `TABLE_TYPE_IDS` tanımlarını kullanarak hem kaynak modeldeki (`src_map`) hem hedef Tekla 19.0 şemasındaki (`DB1_SCHEMA` / `XSLIB_SCHEMA`, `v19_map`) mantıksal tablo indekslerini dinamik olarak eşler (ör. `object`, `part`, `part_attr`, `bolt`, `grid`, `view`, `component`, `string`, `coordsys`).
- Satır göçü `v1` boyutuna uyarlanabilir biçimde yapılır: kaynak satır boyutu v19 ile aynıysa doğrudan aktarılır; büyüdüyse `struct.unpack_from` ve `>= min_size` kontrolleriyle gerekli alanlar çıkarılır (ör. Tekla 2025 `1376B` ve Tekla 2026+ `1416B+` görünüm kayıtlarının ikisi de v19 `1364B` tablosuna aktarılır).

Bu tasarım, `parse_db_version()` ile `> (7, 82)` olan tüm ara sürümlerin (`20.0–2025`) ve büyük ikili format kırılması olmadıkça gelecek sürümlerin (`2027+`) ek sürüm kodu yazılmadan işlenmesini sağlar.

---

## 4. Safe Explode (Güvenli Makro Patlatma) Akışı

Yeni Tekla sürümlerindeki desteklenmeyen bir sistem bileşeni veya plugin doğrudan v19 veritabanında bırakıldığında Tekla Structures 19.0 açılışta veya çizim/güncelleme sırasında çökebilir. **Safe Explode**, bileşen kapsayıcısını (makro kabuğunu) veritabanından temizlerken bileşenin oluşturduğu tüm fiziksel geometriyi (levhalar, kesimler, cıvatalar, kaynaklar, noktalar) bağımsız model nesneleri olarak korur.

### Adım Adım Akış (`convert_db1_or_xslib`)

1. **Özel Bileşen Adlarını Toplama:** `extract_xslib_custom_component_names()` kaynak `xslib.db1` dosyasını `table_type_id` ile okuyup modelde tanımlı özel bileşen adlarını (`xs_custom_names`) çıkarır.
2. **v19 Destek Kontrolü (`is_component_supported_v19`):** `component` tablosundaki her kayıt için `(comp_num, name_sid)` okunur, zincirli metin tablosundan (`_resolve_string_chain`) bileşen adı çözülür ve şu kural uygulanır:
   - `comp_num == 0xFFFFFFFF` (plugin veya özel bileşen): ad `xs_custom_names` içinde **veya** `V19_SUPPORTED_PLUGIN_NAMES` (384 yerleşik v19 plugin adı) içindeyse desteklenir.
   - Sayısal `comp_num` (sistem bileşeni): `V19_SUPPORTED_COMPONENT_IDS` (722 yerleşik v19 bileşen numarası) içindeyse desteklenir.
3. **Kapsayıcı Kayıtların Temizlenmesi:** `explode_all` açık veya (`explode_unsupported` açık ve bileşen desteklenmiyorsa) bileşenin `comp_rid` kimliği `exploded_comp_ids` kümesine eklenir ve ilgili kapsayıcı kayıtları şu tablolardan çıkarılır:
   - `component` ve `detail_component`
   - İkincil parça giriş bağlantıları (`t[20]`)
   - Koordinat sistemi (`coordsys`)
   - Bileşen öznitelik/UDA tabloları (`dblattr`, `strattr`, `comp_attr_202`)
4. **Alt Nesnelerin Bağımsızlaştırılması (`object` Tablosu Göçü):**
   - `rid in exploded_comp_ids` olan makro kapsayıcı nesneleri atlanır (`obj_type >= 100` olan v19 sonrası nesne türleriyle birlikte).
   - `father_id in exploded_comp_ids` olan tüm alt nesneler (parçalar, plakalar, kesimler, cıvatalar, kaynaklar, noktalar) silinmez; bunun yerine:
     - `father_id = rid` yapılır (kendi kendinin üst nesnesi / bağımsız nesne),
     - `owner_id in exploded_comp_ids` ise `owner_id = rid` yapılır,
     - `u13_flag` bit alanı `((u13_flag & 0x3F80) >> 7) | (u13_flag & ~0x3F80)` kaydırmasıyla bağımsız nesne bayraklarına güncellenir.
   - Böylece model geometrisi ve bağlantıları eksiksiz korunur; yalnızca Tekla 19.0'ın açamayacağı parametrik makro sarmalayıcısı kaldırılır.
