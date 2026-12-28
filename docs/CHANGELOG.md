# Changelog

Tüm önemli değişiklikler bu dosyada belgelenir.

## [v1.1.2] — 2026-12-28

### Düzeltmeler
- **"Model on disk is corrupted" hatası:** Başlığında aktif domain listesi bulunan modellerde ID tablosunun ilk ID'si sabit `4096` ile eziliyordu. Artık kaynaktaki değer korunur.
- **Yeni kayıtların ID'leri:** Dönüşümde eklenen kayıtlara ID tablosunun dışından (1000'den başlayarak) numara verilebiliyordu; artık tablo içindeki boş ID'ler kullanılır.
- **Güvenlik kontrolü:** ID tablosu okunamaz veya doğru aktarılamazsa dönüşüm bozuk model üretmek yerine hata vererek durur.

## [v1.1.1] — 2026-12-22

### Düzeltmeler
- **Hedefteki model korunur:** Dönüşüm artık geçici bir klasörde yapılır ve yalnızca tamamen başarılı olursa hedefe taşınır. Dönüşüm veya taşıma yarıda kalırsa hedefteki eski model geri konur; daha önce eski `.db1` / `.db2` dosyaları dönüşüm başlamadan siliniyordu.
- **Çizim uyarısı:** Aktarılmayan çizimlerin sayısı dönüşümden önce gösterilir ve README'de belirtilir.

## [v1.1.0] — 2026-12-22

### Eklenenler
- **20 Dilde Çoklu Dil Desteği (`i18n.py`):** `English`, `Türkçe`, `Deutsch`, `Français`, `Español`, `Português`, `Italiano`, `Nederlands`, `Polski`, `Русский`, `Українська`, `Suomi`, `Svenska`, `Čeština`, `Română`, `العربية (RTL)`, `中文 (简体)`, `日本語`, `한국어`, `हिन्दी`.
- **Otomatik Sistem Dili & Canlı Dil Değiştirme:** İlk açılışta Windows/Qt sistem dili otomatik algılanır; **Ayarlar** penceresinden yeniden başlatma gerekmeden anlık dil değişimi (Arapça için RTL düzeni dahil) ve `QSettings` kalıcı kayıt eklendi.
- **Kapsamlı Yerelleştirme Testleri (`tests/test_i18n.py`):** Tüm 20 dilde eksiksiz anahtar ve `{...}` yer tutucu eşliği doğrulaması eklendi.
- **Açık Kaynak & Dokümantasyon Standartları:** `docs/ARCHITECTURE.md`, `docs/THIRD_PARTY_LICENSES.md`, `.github/CONTRIBUTING.md`, `.github/SECURITY.md`, GitHub Issue/PR şablonları, `pyproject.toml`, ayrı push/PR `ci.yml` iş akışı ve İngilizce/Türkçe çift dilli README (`README.md` + `docs/README.tr.md`).

## [v1.0.0] — 2026-12-20

### Eklenenler
- **Dinamik & Geleceğe Dönük Dönüştürme Motoru (`engine.py`):** Sabit tablo indeksleri yerine Tekla'nın kalıcı 4-baytlık `table_type_id` imzalarıyla dinamik tablo çözümleme ve satır boyutu (`v1`) uyarlamalı geçiş/düşürme altyapısı.
- **Ara Sürüm ve Tekla 2025/2026 Desteği:** Tekla 2025 (`DB v9.60`, `1376B` görünümler dahil) ve Tekla 2026 (`DB v9.66`, `1416B` görünümler dahil) tam doğrulandı; `DB v7.82` üzerindeki ara sürümler ve gelecek sürümler için dinamik uyumluluk eklendi.
- **Tekla 19.0 Bileşen Kataloğu + Otomatik Güvenli Explode (`v19_components.py`):** 722 sistem bileşeni ID'si ve 384 yerleşik eklenti adı gömülü olarak gelir; `xslib.db1` özel bileşenleri tanınır. Tekla 19.0'da desteklenmeyen makrolar kesim, plaka, cıvata, kaynak ve montaj pozları korunarak bağımsız objelere dönüştürülür.
- **Grid & Düzlem UDA Geri Yükleme:** `PlaneWidth`, `PlaneLabel`, `LineExtLeft/Right/Below/Above`, `DrwVisibility`, `AutoDimension`, `PlaneMagnetic` ve `GridX0/Y0/Z0` özellikleri tam aktarılır.
- **Görünüm (View) ve Filtre Aktarımı:** `t180` görünüm bit alanı (`f2`) Tekla 19.0 standardına dönüştürülür, özel filtreler ve `xs_user.*` görünüm referansları aktarılır.
- **Ondalık ve Levha Profili Düzeltmeleri:** `.000000` ondalık sıfır hatası ve `BL → PL` (`BLL` korunarak) düzeltmeleri.
- **Minimalist PySide6 (Qt 6) Masaüstü Arayüzü:** Sürükle-bırak destekli iki durumlu model kartı, animasyonlu pill toggle anahtarları, sağdan kayan günlük çekmecesi ve ayrı `QThread` iş parçacığı.
- **Standalone Windows `.exe` ve GitHub Actions CI/Release İş Akışı.**
