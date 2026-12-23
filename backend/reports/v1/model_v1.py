from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline

from src.veri import metin_temizle, veri_kontrol


def tfidf_olustur() -> TfidfVectorizer:
    """
    Mesajları sayısal özelliklere dönüştürecek
    TF-IDF nesnesini oluşturur.
    """

    return TfidfVectorizer(

        # Metinleri veri.py içerisindeki fonksiyonla temizler.
        preprocessor=metin_temizle,

        # Tek kelimeler ve ikili kelime grupları.
        ngram_range=(1, 2),

        # Maksimum özellik sayısı.
        max_features=20000,

        # En az iki mesajda geçen ifadeler.
        min_df=2,

        # Logaritmik kelime sıklığı.
        sublinear_tf=True,

        # IDF ağırlıklandırması.
        use_idf=True,

        # Vektör normalizasyonu.
        norm="l2",

        # Küçük harf dönüşümü veri.py içerisinde yapılıyor.
        lowercase=False
    )


def modelleri_olustur() -> dict:
    """
    Kullanılacak makine öğrenmesi modellerini oluşturur.
    """

    modeller = {

        # Olasılık tabanlı sınıflandırma modeli.
        "Naive Bayes": MultinomialNB(
            alpha=1.0
        ),

        # Doğrusal olasılıksal sınıflandırma modeli.
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            random_state=42
        ),

        # Doğrusal destek vektör makinesi.
        "Linear SVM": LinearSVC(
            C=1.0,
            max_iter=5000,
            random_state=42
        )
    }

    return modeller


def modelleri_egit(egitim_verisi) -> dict:
    """
    TF-IDF ve sınıflandırma modellerini eğitim
    verisi üzerinde eğitir.
    """

    # Eğitim verisinin geçerliliğini kontrol eder.
    veri_kontrol(egitim_verisi)

    # Ham mesajlar ve hedef etiketleri.
    X = egitim_verisi["text"]
    y = egitim_verisi["label_id"]

    # Modelleri oluşturur.
    modeller = modelleri_olustur()

    # Eğitilmiş modelleri saklayacak sözlük.
    egitilmis_modeller = {}

    # Her modeli ayrı ayrı eğitir.
    for model_adi, model in modeller.items():

        print(f"\n{model_adi} eğitiliyor...")

        # Metin ön işleme, TF-IDF ve model zinciri.
        pipeline = Pipeline([
            ("tfidf", tfidf_olustur()),
            ("model", model)
        ])

        # Modelin öğrenme işlemini gerçekleştirir.
        pipeline.fit(X, y)

        # Eğitilmiş modeli sözlüğe ekler.
        egitilmis_modeller[model_adi] = pipeline

        print(f"{model_adi} eğitimi tamamlandı.")

    return egitilmis_modeller