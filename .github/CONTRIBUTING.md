# Katkıda Bulunma Rehberi (Contributing)

**Tekla Downgrader** projesine katkıda bulunmak istediğiniz için teşekkürler! Hata bildirimi, yeni Tekla sürümü/makro desteği, test veya dokümantasyon iyileştirmesi gibi her türlü katkıyı memnuniyetle karşılıyoruz.

---

## Geliştirme Ortamını Kurma

### Gereksinimler
- Windows 10 / 11
- Python **3.11** veya üzeri
- Git

### Kurulum Adımları

```powershell
git clone https://github.com/ADLMedia/TeklaDowngrader.git
cd TeklaDowngrader
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Uygulamayı kaynak koddan çalıştırmak için:

```powershell
python app.py
```

---

## Test ve Doğrulama

Pull Request açmadan önce aşağıdaki kontrollerin tamamının hatasız geçtiğinden emin olun:

1. **Sözdizimi Kontrolü:**
   ```powershell
   python -m compileall -q app.py src tests
   ```
2. **Birim Testleri (`unittest`):**
   ```powershell
   python -m unittest discover -s tests -v
   ```
3. **İsteğe Bağlı Statik Kontrol (`ruff`):**
   ```powershell
   pip install ruff
   ruff check app.py src tests
   ```

---

## Yerel Tek Dosya `.exe` Derleme

PyInstaller paketleme değişikliğini test etmek için:

```powershell
pip install pyinstaller
python -m PyInstaller --noconfirm --clean TeklaDowngrader.spec
```

Oluşan `dist\TeklaDowngrader.exe` dosyasını çalıştırıp açıldığını doğrulayın. (`dist/` ve `build/` klasörleri `.gitignore` içindedir; repoya eklemeyin.)

---

## Gizlilik ve Test Verisi Kuralları

> [!IMPORTANT]
> **Gerçek müşteri modellerini veya kişisel verileri asla repoya eklemeyin.**

- `.db1`, `.db2`, `xslib.db1` gibi gerçek proje dosyalarını commit etmeyin.
- `downgrader.log` günlük dosyalarını veya kişisel bilgisayar yollarını (`C:\Users\...`) kod, test veya ekran görüntülerinde bırakmayın.
- Birim testlerinde yalnızca `tests/test_engine.py` içinde üretilen küçük, sentetik ikili (binary) test verileri kullanın.

---

## Dal (Branch) ve Pull Request Akışı

1. `main` dalından açıklayıcı bir yeni dal oluşturun (`feat/...`, `fix/...`, `docs/...`, `chore/...`).
2. Değişikliklerinizi küçük, odaklı ve anlaşılır commit'lere bölün (ör. `fix(engine): ...`, `docs: ...`, `test: ...`).
3. Mevcut çalışan motor veya arayüz davranışını bozmadığınızdan emin olmak için birim testlerini çalıştırın ve yeni davranışlar için test ekleyin.
4. PR şablonundaki kontrol listesini doldurarak `main` dalına Pull Request açın.
