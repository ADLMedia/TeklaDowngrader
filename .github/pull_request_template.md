## Özet
<!-- Bu Pull Request neyi değiştiriyor ve neden gerekli? -->

## Değişiklik Türü
- [ ] Hata düzeltmesi (`fix`)
- [ ] Yeni özellik (`feat`)
- [ ] Dokümantasyon (`docs`)
- [ ] CI / Paketleme / Bakım (`ci` / `chore`)
- [ ] Test (`test`)

## İlgili Issue
<!-- Varsa: Closes #123 -->

## Doğrulama Kontrol Listesi
- [ ] `python -m compileall -q app.py src tests` hatasız tamamlandı.
- [ ] `python -m unittest discover -s tests -v` tüm testler geçti.
- [ ] Değişiklikler mevcut dönüşüm motorunu veya arayüz akışını bozmuyor.
- [ ] Repoya gerçek müşteri modeli (`.db1`/`.db2`), `downgrader.log` veya kişisel dosya yolu eklenmedi.
