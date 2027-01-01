# PhisGuard AI

Türkçe dolandırıcılık mesajlarının makine öğrenmesi ve doğal dil işleme yöntemleriyle tespit edilmesini amaçlayan web ve Android destekli bir güvenlik uygulamasıdır.

## Hızlı başlangıç (Windows PowerShell)

Windows'ta Python 3.13.3 ile test edildi. Web arayüzü ve mobil API aynı komutla açılır. Manuel mesaj analizi için Gmail hesabı, Android cihaz veya yeniden model eğitimi gerekmez.

### İlk kurulum

PowerShell'i `main.py` ve `requirements.txt` dosyalarının bulunduğu proje klasöründe açın. İlk kurulumda paketleri indirmek için internet bağlantısı gerekir.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
python main.py
```

### Sonraki açılışlar

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```

PowerShell etkinleştirme betiğini engellerse sanal ortamın Python yorumlayıcısını doğrudan kullanabilirsiniz. Kurulum için `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`, başlatmak için `.\.venv\Scripts\python.exe main.py` çalıştırın.

### İlk analiz

1. Tarayıcı açılmazsa terminaldeki Streamlit adresine gidin. Varsayılan adres [127.0.0.1:8501](http://127.0.0.1:8501).
2. **Mesaj Analizi** sayfasına gidin. Örnek olarak “Yarın saat üçte kütüphanede buluşalım.” yazın ve analizi başlatın.
3. Sınıflandırma sonucunu inceleyin. **Mobil Mesajlar** sayfasında API bağlantısını kontrol edin.
4. Uygulamayı kapatmak için terminalde **Ctrl+C** tuşlarına basın. Tarayıcı sekmesini kapatmak servisleri durdurmaz.

### Başlatma ve sorun giderme

`main.py`, `src/baslat.py` içindeki başlatma fonksiyonunu çağırır. Önce mobil API modeli yükler. Başlatıcı [durum denetiminden](http://127.0.0.1:8000/durum) hazır yanıtı aldıktan sonra Streamlit'i açar.

- **8000 portu kullanımda** uyarısında önceki PhisGuard oturumunu kendi terminalinden kapatıp tekrar deneyin. Uvicorn'u ayrıca çalıştırmayın.
- **Model yükleme hatası** alırsanız `models/dolandiricilik_modeli.joblib` dosyasının mevcut olduğunu ve kurulumun doğru sanal ortamda tamamlandığını kontrol edin.
- [API belgeleri](http://127.0.0.1:8000/docs) üzerinden `GET /durum`, `POST /analiz` ve `GET /ozet` uçlarını inceleyebilirsiniz.

### Otomatik testler

Etkin sanal ortamda, proje kökünde çalıştırın.

```powershell
python -m pytest -v
```

Windows üzerinde temiz sanal ortamda 67 test geçti. Bu sayı yazılım testlerini ifade eder. Model başarımı aşağıdaki deney sonuçlarında ayrıca değerlendirilmiştir.

### İsteğe bağlı Gmail bağlantısı

Gmail taraması için kullanıcı kendi Google Cloud projesini ve test hesabını kullanabilir. [Google Gmail API Python kılavuzu](https://developers.google.com/workspace/gmail/api/quickstart/python) üzerinden API ve istemci ayarlarını yapın.

1. Google Cloud projenizde Gmail API'yi etkinleştirin. Google Auth Platform'da izin ekranını yapılandırın. Harici kullanıcılarla test modundaysanız kullanacağınız hesabı test kullanıcılarına ekleyin.
2. **Clients → Create Client → Desktop app** seçeneğiyle OAuth istemcisi oluşturun. İndirilen JSON dosyasını proje kökünde oluşturacağınız `config` klasörüne `credentials.json` adıyla kaydedin.
3. Uygulamada **E-posta Analizi** sayfasından taramayı başlatın. Tarayıcıda izinleri inceleyip seçtiğiniz hesap için salt okunur Gmail erişimini onaylayın.
4. Bağlantı sorunu yaşarsanız etkin sanal ortamda `python -m src.gmail` ile yetkilendirmeyi kontrol edin.

Oturum belirteci Windows'ta `%LOCALAPPDATA%\PhisGuardAI\token.json` dosyasında saklanır. Bu dosyayı ve OAuth istemci dosyasını Git'e veya paylaşılan ZIP arşivlerine eklemeyin.

## Projenin Amacı

SMS ve e-posta yoluyla gerçekleştirilen dolandırıcılık girişimlerini analiz etmek, şüpheli mesajları belirlemek ve kullanıcıları potansiyel güvenlik risklerine karşı uyarmaktır.

## Özellikler

- Türkçe mesaj sınıflandırma
- SMS ve e-posta analizi
- Makine öğrenmesi tabanlı dolandırıcılık tespiti
- Kelime ve karakter tabanlı özellik çıkarımı
- Hibrit metin temsil yöntemi
- Model karşılaştırması ve hiperparametre optimizasyonu
- Karar eşiği analizi
- Model kararlarının açıklanması
- Gmail entegrasyonu
- Streamlit web arayüzü
- FastAPI tabanlı mobil servis
- Native Android uygulaması
- Kontrollü test SMS'lerinin otomatik analizi
- Şüpheli mesaj bildirimleri
- Mobil oturum geçmişi

## Kullanılan Teknolojiler

| Teknoloji | Kullanım amacı |
|---|---|
| Python | Ana uygulama ve makine öğrenmesi |
| Scikit-learn | Model eğitimi ve değerlendirme |
| Pandas | Veri işleme |
| NumPy | Sayısal işlemler |
| TF-IDF | Metinlerin sayısal temsili |
| Joblib | Model saklama |
| Streamlit | Web arayüzü |
| FastAPI | REST API |
| Uvicorn | API sunucusu |
| Java | Android uygulaması |
| Android Studio | Mobil uygulama geliştirme |
| Gradle | Android derleme işlemleri |
| Gmail API | E-posta entegrasyonu |
| Matplotlib | Veri görselleştirme |

## Veri Seti

Veriler Parquet formatında üç ayrı bölümde saklanmaktadır.

- `data/train.parquet`: Eğitim verileri
- `data/validation.parquet`: Doğrulama verileri
- `data/test.parquet`: Test verileri

## Makine Öğrenmesi Modelleri

Projede üç farklı sınıflandırma algoritması karşılaştırılmıştır:

- Linear SVM
- Naive Bayes
- Logistic Regression

Kelime tabanlı, karakter tabanlı ve hibrit özellik çıkarım yöntemleri üzerinde deneyler gerçekleştirilmiştir.

## Deney Sonuçları

### İlk Model Karşılaştırması

| Model | Accuracy | F1-Score |
|---|---:|---:|
| Linear SVM | %100 | %100 |
| Naive Bayes | %99,82 | %99,81 |
| Logistic Regression | %99,27 | %99,22 |

Bu değerler ilk deney sonuçlarıdır ve sistemin genel performansını tek başına temsil etmez.

### İlk Nihai Test Sonuçları

| Metrik | Linear SVM |
|---|---:|
| Accuracy | %76,01 |
| Precision | %64,16 |
| Recall | %100 |
| F1-Score | %78,17 |

### V2 Model Deneyleri

| Yöntem | Model | Macro F1 |
|---|---|---:|
| Hibrit | Linear SVM | %81,43 |
| Karakter | Linear SVM | %78,86 |
| Karakter | Naive Bayes | %78,29 |
| Hibrit | Logistic Regression | %77,84 |
| Hibrit | Naive Bayes | %76,99 |
| Karakter | Logistic Regression | %76,94 |
| Kelime | Linear SVM | %75,35 |
| Kelime | Logistic Regression | %73,14 |
| Kelime | Naive Bayes | %71,31 |

### Hiperparametre Optimizasyonu

En yüksek doğruluk değerini veren deney yapılandırması:

- Model: Linear SVM
- C: 0.5
- Class weight: balanced
- Accuracy: %82,41
- F1-Score: %85,23
- Macro F1: %81,74

### E-posta Modeli Karşılaştırması

| Metrik | V2 | V3 aday |
|---|---:|---:|
| Yanlış pozitif | 77 | 13 |
| Yanlış negatif | 0 | 90 |
| Yanlış pozitif oranı | %18,69 | %3,16 |
| Recall | %100 | %75 |
| Macro F1 | %90,02 | %86,27 |

V3 aday modeli yanlış pozitif oranını azaltırken dolandırıcılık mesajlarını yakalama oranında düşüş göstermiştir. Bu sonuç, yanlış pozitif ve yanlış negatif kararlar arasındaki dengeyi ortaya koymaktadır.

## Sistem Mimarisi

Android uygulaması HTTP üzerinden Python API sunucusuna bağlanır. Mesajlar bilgisayarda çalışan makine öğrenmesi modeli tarafından değerlendirilir ve analiz sonucu mobil uygulamaya döndürülür.

Web arayüzü de Python tabanlı analiz altyapısını kullanır.

## Android Uygulaması

Android uygulaması Java ile geliştirilmiştir.

Uygulama aşağıdaki işlevleri desteklemektedir:

- Manuel mesaj analizi
- Normal ve şüpheli mesaj örnekleri
- API bağlantı kontrolü
- Kontrollü test SMS analizi
- Şüpheli mesaj bildirimi
- Oturum geçmişi

Android emülatöründe ve fiziksel Android cihazda bağlantı ve analiz testleri gerçekleştirilmiştir.

Varsayılan API yalnızca bilgisayarın 127.0.0.1 adresini dinler. Fiziksel telefonun bu servise ulaşması için ayrıca bağlantı yapılandırması gerekir. Bilgisayarın yerel ağ IP adresini telefona yazmak tek başına yeterli değildir.

## Proje Dizin Yapısı

```text
mbu1-proje/
├── config/           # İsteğe bağlı, yerel Gmail ayarları
├── data/
├── models/
│   ├── dolandiricilik_modeli.joblib
│   └── posta_aday_v3.joblib
├── notebooks/
├── reports/
│   ├── grafikler/
│   └── v1/
├── src/
├── tests/
├── .streamlit/
├── .gitignore
├── main.py
├── README.md
└── requirements.txt
```

## Güvenlik ve Gizlilik

- Gmail kimlik bilgileri herkese açık depolarda paylaşılmamalıdır.
- Mobil uygulama geçmiş SMS mesajlarına erişmez.
- Otomatik SMS analizi kontrollü test mesajlarıyla sınırlandırılmıştır.
- Yerel HTTP bağlantısı geliştirme ve sunum amaçlıdır.
- Gerçek kişisel mesajlar yerine örnek mesajlarla test yapılmalıdır.
- Modelin karar skoru bir olasılık değeri değildir.
- Model yanlış pozitif ve yanlış negatif sonuçlar üretebilir.

## Gelecekte Yapılabilecek Geliştirmeler

- Daha kapsamlı Türkçe veri setleri
- Transformer tabanlı dil modelleri
- URL güvenlik analizi
- Güvenli HTTPS tabanlı istemci-sunucu iletişimi
- Cihaz üzerinde çalışan makine öğrenmesi modeli
- Model performansının yeni veri setleriyle doğrulanması

## Sonuç

PhisGuard AI, doğal dil işleme ve makine öğrenmesi yöntemlerini web ve mobil uygulamalarla birleştiren bir dolandırıcılık tespit prototipidir. Proje kapsamında veri işleme, model eğitimi, performans değerlendirmesi, API geliştirme ve Android entegrasyonu gerçekleştirilmiştir.

## Geliştirici

Mustafa Bulğurcu

Bilgisayar Mühendisliği

İskenderun Teknik Üniversitesi

## Veri Seti Kaynağı ve Lisansı

- Veri seti: Oltanom Turkish Phishing & Smishing Dataset
- Veri seti sağlayıcısı: Oltanom
- Platform: Hugging Face
- Lisans: CC BY 4.0
- Kaynak: https://huggingface.co/datasets/Oltanom/turkish-phishing-synthetic

Veri seti sentetik Türkçe mesajlardan oluşmaktadır.
Proje kapsamında model eğitimi, doğrulama, test ve
metin ön işleme işlemlerinde kullanılmıştır.

Lisans: https://creativecommons.org/licenses/by/4.0/