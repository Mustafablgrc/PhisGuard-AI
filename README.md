# 🛡️ PhisGuard AI

PhisGuard AI, Türkçe SMS ve e-postaları makine öğrenmesiyle analiz ederek olası dolandırıcılık girişimlerini işaretler. Web arayüzünde bir mesajı elle deneyebilir, modelin kararını inceleyebilir ve deney sonuçlarını karşılaştırabilirsiniz.

## 🚀 Hızlı başlangıç · Windows PowerShell

**Python 3.13.3 ile test edildi.** İlk deneme için Gmail hesabı veya Android telefon gerekmez. Eğitilmiş model projeye dahildir.

### İlk kurulum

1. Depoyu klonlayın veya GitHub'dan indirdiğiniz ZIP dosyasını bir klasöre çıkarın.
2. VS Code'da `backend` ve `android` klasörlerini birlikte gördüğünüz ana klasörü açın.
3. **Terminal → New Terminal** menüsünden PowerShell açın. Aşağıdaki komutları sırayla çalıştırın. Paketlerin ilk kurulumu için internet bağlantısı gerekir.

```powershell
Set-Location .\backend
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
python main.py
```

`pip check` adımında `No broken requirements found.` çıktısı beklenir. **`python main.py` mobil API'yi ve web arayüzünü tek terminalde başlatır.** API hazır olduğunda Streamlit açılır. Terminali kullanım boyunca açık tutun.

### İlk mesajı analiz edin

1. Tarayıcı otomatik açılmazsa terminalde yazan adrese gidin. Varsayılan adres [http://127.0.0.1:8501](http://127.0.0.1:8501).
2. **Mesaj Analizi** sayfasına “Yarın saat üçte kütüphanede buluşalım.” yazıp analizi başlatın. Sonuç ekranında modelin sınıflandırmasını inceleyin.
3. [API durumunu kontrol edin](http://127.0.0.1:8000/durum). Servis çalışıyorsa `{"durum":"hazir"}` yanıtını görürsünüz.
4. İki servisi birlikte kapatmak için terminalde **Ctrl+C** tuşlarına basın.

### Sonraki açılışlar

Projenin ana klasöründe yeni bir PowerShell terminali açın. Kurulumu tekrarlamadan şu komutları çalıştırın.

```powershell
Set-Location .\backend
.\.venv\Scripts\Activate.ps1
python main.py
```

Terminal zaten `backend` klasöründeyse ilk satırı atlayın. Sanal ortam etkinleştirme sorunları için [Python kurulum ve sorun giderme rehberine](backend/README.md) bakın.

## 📱 Gmail ve Android

- **Gmail** bağlantısı isteğe bağlıdır. [Gmail kurulum adımlarını](backend/README.md) izleyerek kendi OAuth istemcinizi yapılandırın. Uygulama salt okunur erişim ister. Kimlik dosyalarını ve oturum belirteçlerini paylaşmayın.
- **Android** uygulaması mesajları analiz için bilgisayardaki FastAPI servisine gönderir. Varsayılan servis yalnızca bilgisayardaki `127.0.0.1:8000` adresini dinler. Fiziksel telefon bağlantısı için ek yapılandırma gerekir. [Android kurulum rehberini açın](android/KURULUM.txt).

## 🧪 Testler ve model değerlendirmesi

Windows'ta Python 3.13.3 ile oluşturulan temiz sanal ortamda **67 otomatik testin tamamı geçti**. Testleri tekrarlamak için uygulamayı kapattıktan sonra sanal ortamın etkin olduğu `backend` klasöründe çalıştırın.

```powershell
python -m pytest -v
```

Testler yazılımın belirli girdilerde beklenen davranışı gösterip göstermediğini denetler. Sınıflandırma başarımını incelemek için [model karşılaştırmalarına](backend/README.md) ve [deney raporlarına](backend/reports/) bakın. Deneylerde kelime ve karakter tabanlı TF-IDF özellikleri, farklı sınıflandırıcılar, model parametreleri ve karar eşikleri karşılaştırılmıştır.

## 🛠️ Kullanılan teknolojiler

| Teknoloji | Kullanım alanı |
|---|---|
| Python ve scikit-learn | Metin işleme, model eğitimi ve sınıflandırma |
| Streamlit | Web arayüzü ve sonuçların görselleştirilmesi |
| FastAPI ve Uvicorn | Mobil analiz servisi |
| Gmail API | Yetkilendirilen hesaptaki e-postaların okunması |
| Java ve Android Studio | Android uygulaması |
| pytest | Otomatik yazılım testleri |
| Git ve GitHub | Sürüm kontrolü ve proje paylaşımı |

## 📁 Proje yapısı

| Yol | İçerik |
|---|---|
| [backend/main.py](backend/main.py) | Uygulamanın giriş noktası |
| [backend/src/](backend/src/) | Servislerin başlatılması, veri işleme, model, API ve arayüz |
| [backend/requirements.txt](backend/requirements.txt) | Python paketleri ve sürümleri |
| [backend/data/](backend/data/) | Eğitim, doğrulama ve test verileri |
| [backend/models/](backend/models/) | Kaydedilmiş model dosyaları |
| [backend/tests/](backend/tests/) | Otomatik testler |
| [backend/reports/](backend/reports/) | Deney sonuçları ve grafikler |
| [android/](android/) | Android kaynak kodu ve Gradle yapılandırması |

## 📊 Veri seti

Oltanom tarafından Hugging Face üzerinde yayımlanan [Turkish Phishing & Smishing Dataset](https://huggingface.co/datasets/Oltanom/turkish-phishing-synthetic), sentetik Türkçe mesajlardan oluşur. Projede metin ön işleme, model eğitimi, doğrulama ve test için kullanılmıştır. Veri setinin lisansı [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) olarak belirtilmiştir.

## 📌 Kapsam ve sınırlılıklar

PhisGuard AI akademik amaçla geliştirilmiş bir prototiptir. Model normal mesajları şüpheli olarak işaretleyebilir veya dolandırıcılık girişimlerini gözden kaçırabilir. Normal sınıflandırması, mesajdaki bağlantıların güvenli olduğunu garanti etmez.

## 👨‍💻 Geliştirici

**Mustafa Bulğurcu**  
İskenderun Teknik Üniversitesi · Bilgisayar Mühendisliği
