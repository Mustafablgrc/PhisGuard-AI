# PhisGuard AI

Türkçe dolandırıcılık mesajlarının makine öğrenmesi ve doğal dil işleme yöntemleriyle tespit edilmesini amaçlayan web ve Android destekli bir güvenlik uygulamasıdır.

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

## Kurulum

Python sanal ortamının oluşturulması:

```powershell
python -m venv .venv
```

Sanal ortamın etkinleştirilmesi:

```powershell
.\.venv\Scripts\Activate.ps1
```

Gerekli kütüphanelerin yüklenmesi:

```powershell
pip install -r requirements.txt
```

## Web Uygulamasının Başlatılması

```powershell
python main.py
```

## Mobil API Sunucusunun Başlatılması

Yerel bilgisayarda çalıştırmak için:

```powershell
python -m uvicorn src.mobil_api_panel:app --host 127.0.0.1 --port 8000 --no-access-log
```

API dokümantasyonu:

`http://127.0.0.1:8000/docs`

API uç noktaları:

- GET /durum
- POST /analiz

## Mobil Kontrol Paneli

```powershell
python -m streamlit run src/arayuz_mobil.py --server.address 127.0.0.1
```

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

Fiziksel cihaz bağlantısında bilgisayarın yerel IP adresine uygun yapılandırma gereklidir.

## Proje Dizin Yapısı

```text
mbu1-proje/
├── config/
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

Mustafa Bulğurcu  232523065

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