# Changelog

Tüm önemli değişiklikler bu dosyada belgelenir.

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
