🌐 [English](../README.md) | **Türkçe**

<p align="center">
  <img src="../assets/app_logo.png" alt="Tekla Downgrader Logo" width="96" />
</p>

<h1 align="center">Tekla Downgrader</h1>

<p align="center">
  Yeni sürüm <strong>Tekla Structures</strong> modellerini (2016–2026 ve sonrası) <strong>Tekla Structures 19.0</strong> biçimine dönüştüren açık kaynaklı Windows masaüstü uygulaması.
</p>

<p align="center">
  <a href="https://github.com/ADLMedia/TeklaDowngrader/releases/latest">
    <img src="https://img.shields.io/github/v/release/ADLMedia/TeklaDowngrader?color=0D9488&label=S%C3%BCr%C3%BCm" alt="Latest Release" />
  </a>
  <a href="https://github.com/ADLMedia/TeklaDowngrader/actions/workflows/ci.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/ADLMedia/TeklaDowngrader/ci.yml?label=CI" alt="CI Status" />
  </a>
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-0D9488" alt="Windows" />
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB" alt="Python" />
  <a href="../LICENSE">
    <img src="https://img.shields.io/badge/Lisans-MIT-16A34A" alt="MIT License" />
  </a>
</p>

<p align="center">
  <img src="screenshot.png" alt="Tekla Downgrader Arayüzü" width="700" />
</p>

---

## Öne Çıkan Özellikler

- **Dinamik Sürüm ve İleriye Dönük Uyumluluk:** Tekla'nın ikili `.db1` / `xslib.db1` dosyalarını sabit tablo indeksleri yerine kalıcı 4-baytlık **`table_type_id`** imzaları ve uyarlanabilir satır boyutlarıyla çözer. Tüm ara sürümler (v19.0 üstü) ve büyük format kırılması olmadıkça gelecek Tekla sürümleriyle (2027+) uyumlu çalışır.
- **Akıllı Makro Patlatma (Safe Explode):** Tekla 19.0'da bulunmayan sistem bileşenlerini, plugin'leri veya özel bileşenleri otomatik tespit eder; bileşen kapsayıcısını güvenli biçimde patlatırken tüm alt parçaları, levhaları, kesimleri, cıvataları ve kaynakları korur.
- **Tam Model Aktarımı:** Parçalar, poligon levhalar, kesimler, cıvatalar, kaynaklar, akslar (grid), fazlar, kullanıcı tanımlı öznitelikler (UDA), `xslib.db1` özel bileşen kütüphanesi, `.db2` numaralandırma veritabanı ve model görünümleri (view & filtreler).
- **Otomatik Onarımlar:**
  - Ölçü birimlerinde oluşan fazla ondalık sıfırlarını (`XS_UNITDECIMALS_*`) düzeltir.
  - Levha profil adlarındaki `BL` → `PL` dönüşümünü otomatik onarır.
  - Aks koordinatlarındaki virgüllü ondalıkları ve eksik aks düzlemlerini Tekla 19.0 formatına uyarlar.
- **Minimalist PySide6 (Qt 6) Arayüz:** Sürükle-bırak model seçimi, anlık model analizi, arka planda donmadan çalışan dönüşüm motoru ve sağdan açılan ayrıntılı günlük çekmecesi.
- **20 Dilde Çoklu Dil Desteği (Multi-Language + RTL):** İlk açılışta Windows sistem dilini otomatik algılar; **Ayarlar** üzerinden yeniden başlatma gerekmeden anlık dil değişimi (Arapça için sağdan sola RTL düzeni dahil) sunar.

---

## Desteklenen Arayüz Dilleri (20)

Tekla Downgrader masaüstü arayüzü **20 dili** yerleşik olarak destekler (üst çubuktaki Ayarlar simgesinden anlık olarak değiştirilebilir):

`English` · `Türkçe` · `Deutsch` · `Français` · `Español` · `Português` · `Italiano` · `Nederlands` · `Polski` · `Русский` · `Українська` · `Suomi` · `Svenska` · `Čeština` · `Română` · `العربية (RTL)` · `中文 (简体)` · `日本語` · `한국어` · `हिन्दी`

---

## Tekla Sürüm Uyumluluk Matrisi

| Kaynak Tekla Sürümü | Veritabanı (`.db1`) Sürümü | Durum | Notlar |
| :--- | :--- | :--- | :--- |
| **Tekla Structures 19.0** | `7.82` | Hedef Sürüm | Zaten v19.0 olduğu için dönüştürme gerekmez. |
| **Tekla Structures 20.0 – 2024** | `> 7.82` – `9.5x` | **Desteklenir** | Dinamik `table_type_id` ve uyarlanabilir satır göçü ile otomatik işlenir. |
| **Tekla Structures 2025** | `9.60` | **Doğrulandı** | Parça, cıvata, aks, makro ve görünüm (`1376B`) aktarımı gerçek modellerde test edildi. |
| **Tekla Structures 2026** | `9.66` | **Doğrulandı** | Tüm tablolar, özel bileşenler, `.db2`, `options_model.db` ve görünümler (`1416B`) doğrulandı. |
| **Tekla Structures 2027+** | `> 9.66` | **İleriye Dönük Uyumlu*** | \*Tekla, temel ikili tablo yapısını (gzip/tablo çerçevesi ve kalıcı `table_type_id` alanlarını) kökten değiştirmediği sürece ek sürüm kodu gerekmeden çalışır. |

> [!NOTE]
> **Çizimler aktarılmaz.** Çizim dosyaları (`drawings\*.dg`) Tekla 19.0'da açılamaz; dönüştürülen modelde yeniden oluşturulmaları gerekir.

> [!NOTE]
> **İleriye dönük uyumluluk sınırı:** Gelecek bir Tekla sürümü mevcut bir tablonun sonuna yeni alanlar eklerse veya yeni tablolar ekleyip indeksleri kaydırırsa motor bunu otomatik tolere eder. Ancak Tekla veritabanı konteynerini tamamen değiştirirse (ör. SQLite/şifreli yeni motor) yeni bir güncelleme gerekir.

---

## İndirme ve Kullanım (Son Kullanıcı)

Python kurulumu gerekmez.

1. [**Releases**](https://github.com/ADLMedia/TeklaDowngrader/releases/latest) sayfasından `TeklaDowngrader.exe` dosyasını indirin.
2. Uygulamayı çalıştırın ve dönüştürmek istediğiniz Tekla model klasörünü pencereye sürükleyip bırakın (veya **veya seç** ile klasörü gösterin).
3. Hedef klasörü kontrol edin (varsayılan olarak `<ModelAdı>_v19` oluşturulur; kaynak klasör hiçbir zaman değiştirilmez).
4. **v19'a Dönüştür** butonuna tıklayın ve tamamlandığında **Klasörü Aç** ile oluşan modeli Tekla Structures 19.0'da açın.

> [!IMPORTANT]
> Dönüşüm işlemi kaynak model klasörünü yalnızca **okur**, üzerine yazmaz. Yine de önemli projelerde işlem öncesinde model yedeğinizi saklamanız önerilir.

---

## Geliştirici Kurulumu ve Derleme

### Gereksinimler
- Windows 10 / 11
- Python 3.11 veya üzeri

### Kaynak Koddan Çalıştırma

```powershell
git clone https://github.com/ADLMedia/TeklaDowngrader.git
cd TeklaDowngrader
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

### Birim Testlerini Çalıştırma

```powershell
python -m unittest discover -s tests -v
```

### Tek Dosya `.exe` Derleme (PyInstaller)

```powershell
python -m PyInstaller --noconfirm --clean TeklaDowngrader.spec
# Çıktı: dist\TeklaDowngrader.exe
```

---

## Proje Yapısı

```text
TeklaDowngrader/
├── app.py                              # Uygulama giriş noktası
├── pyproject.toml                      # Proje meta verileri, bağımlılıklar ve lint ayarları
├── TeklaDowngrader.spec                # PyInstaller tek dosya .exe yapılandırması
├── requirements.txt                    # Python çalışma zamanı bağımlılıkları
├── README.md                           # İngilizce ana README
├── LICENSE                             # MIT Lisansı
├── assets/
│   ├── app_icon.ico                    # Windows uygulama ikonu
│   └── app_logo.png                    # Uygulama logosu
├── docs/
│   ├── README.tr.md                    # Türkçe dokümantasyon
│   ├── ARCHITECTURE.md                 # İkili veritabanı çözümleme ve Safe Explode mimarisi
│   ├── CHANGELOG.md                    # Sürüm geçmişi
│   ├── THIRD_PARTY_LICENSES.md         # Üçüncü taraf lisans bildirimleri (PySide6 LGPLv3 vb.)
│   ├── screenshot-en.png               # İngilizce arayüz ekran görüntüsü
│   └── screenshot.png                  # Türkçe arayüz ekran görüntüsü
├── src/
│   └── tekla_downgrader/
│       ├── __init__.py                 # Paket sürümü (v1.1.2) ve başlatıcı
│       ├── engine.py                   # Dinamik ikili veritabanı dönüştürme motoru
│       ├── i18n.py                     # 20 dilli arayüz yerelleştirme ve sistem dili algılama
│       ├── v19_components.py           # Tekla 19.0 sistem bileşen ve plugin kayıt listesi
│       ├── main_window.py              # PySide6 ana pencere
│       ├── theme.py                    # Renk paleti, QSS stili ve SVG ikonlar
│       ├── worker.py                   # QThread analiz ve dönüşüm işçileri
│       └── widgets/
│           ├── drop_card.py            # İki durumlu sürükle-bırak ve özet kartı
│           ├── toggle.py               # Animasyonlu pill toggle bileşeni
│           └── log_drawer.py           # Sağdan açılan günlük çekmecesi
├── tests/
│   ├── test_engine.py                  # Motor, sürüm algılama ve ileri uyumluluk testleri
│   └── test_i18n.py                    # 20 dil anahtar/yer tutucu ve yerel ayar testleri
└── .github/
    ├── CONTRIBUTING.md                 # Katkıda bulunma rehberi
    ├── SECURITY.md                     # Güvenlik politikası ve bildirim süreci
    ├── ISSUE_TEMPLATE/                 # Hata bildirimi ve özellik isteği şablonları
    ├── pull_request_template.md        # Pull Request kontrol listesi
    └── workflows/
        ├── ci.yml                      # Push / PR birim testleri ve sözdizimi/lint CI
        └── release.yml                 # Etiket (v*) bazlı Windows .exe build ve GitHub Release
```

Teknik ayrıntılar (`.db1` / `xslib.db1` ikili biçimi, `table_type_id` çözümleme ve Safe Explode akışı) için [ARCHITECTURE.md](ARCHITECTURE.md) belgesine, sürüm geçmişi için [CHANGELOG.md](CHANGELOG.md) dosyasına, katkı kuralları için [.github/CONTRIBUTING.md](../.github/CONTRIBUTING.md) ve güvenlik politikası için [.github/SECURITY.md](../.github/SECURITY.md) dosyalarına göz atabilirsiniz.

---

## Lisans

Bu proje [MIT Lisansı](../LICENSE) ile lisanslanmıştır. Üçüncü taraf bileşenlerin (PySide6 / Qt LGPLv3, PyInstaller vb.) lisans bilgileri için [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) dosyasına bakın.  
*Tekla Structures, Trimble Inc.'in tescilli ticari markasıdır. Bu proje bağımsız bir açık kaynak araçtır ve Trimble Inc. ile resmi bir bağlantısı yoktur.*

---

## ADLMedia Tekla Araçları

- **[FerroCore](https://github.com/ADLMedia/FerroCore):** Tekla Structures (19.0–2026.0) için çelik metraj, stok düşümü ve 2D CAD Kesim Föyü PDF uygulaması.
- **[Lyta](https://github.com/ADLMedia/Lyta):** Tekla NC dosyalarını ProNest ve DXF tabanlı nesting yazılımlarına uygun biçime dönüştüren araç.
- **[TeklaSteelStair](https://github.com/ADLMedia/TeklaSteelStair)** — Tekla Structures (19.0-2026+) için parametrik çelik merdiven ve korkuluk eklenti paketi (SteelStair & SteelStairPro).
- **[FerroStatik](https://github.com/ADLMedia/FerroStatik)** — Tekla Structures modellerinden (19.0-2026.0) doğrudan ön yapısal analiz ve çelik eleman/birleşim kontrolleri yapan masaüstü aracı.
