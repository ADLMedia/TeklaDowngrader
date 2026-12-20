# Güvenlik Politikası (Security Policy)

## Desteklenen Sürümler

| Sürüm | Destek Durumu |
| :--- | :--- |
| `1.x` (`v1.0.0` ve sonrası) | Destekleniyor |
| `< 1.0.0` | Desteklenmiyor |

---

## Güvenlik Açığı Bildirimi

Bir güvenlik açığı tespit ettiyseniz lütfen bunu **herkese açık bir GitHub Issue olarak açmayın**.

Bunun yerine:
1. GitHub deposundaki **Security → Advisories → Report a vulnerability** (GitHub Private Vulnerability Reporting) bölümünü kullanın:  
   https://github.com/ADLMedia/TeklaDowngrader/security/advisories/new
2. Raporunuzda şu bilgileri paylaşın:
   - Etkilenen Tekla Downgrader sürümü ve Windows ortamı
   - Sorunun yeniden üretilme adımları (mümkünse anonimleştirilmiş veya sentetik minimal örnek dosya ile)
   - Olası etki ve varsa çözüm öneriniz

Bildiriminiz en kısa sürede incelenir ve düzeltme yayınlanana kadar gizli tutulur.

---

## Güvenlik Kapsamı ve Veri Güvenliği Notları

- **Yerel ve Çevrimdışı Çalışma:** Tekla Downgrader tamamen yerel çalışır; herhangi bir ağ isteği göndermez, telemetri toplamaz veya model verilerini dışarıya aktarmaz.
- **Kaynak Klasör Koruması:** Dönüşüm motoru kaynak model klasörünü yalnızca **okur**, üzerine yazmaz ve hedef klasörün kaynak klasörle aynı veya alt klasörü olmasını engeller. Yine de kritik projelerde işlem öncesinde yedeğinizi almanız önerilir.
- **Bozuk / Güvenilmeyen Dosyalar:** `.db1`, `.db2`, `environment.db` ve `options_model.db` dosyaları gzip ile sıkıştırılmış ikili dosyalardır. Güvenilmeyen kaynaklardan gelen bozuk/özel hazırlanmış arşivlere karşı sınır ve başlık doğrulaması yapılır; olası ayrıştırıcı (parser) taşması veya beklenmedik çökme durumlarını yukarıdaki kanaldan bildirebilirsiniz.
