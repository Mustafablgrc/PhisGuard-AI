import joblib

from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from src.veri import veri_yukle, PROJE_DIZINI
from src.deney import hibrit_tfidf_olustur


# Eğitilmiş modellerin kaydedileceği klasör.
MODEL_DIZINI = PROJE_DIZINI / "models"

# Nihai modelin dosya yolu.
MODEL_YOLU = MODEL_DIZINI / "dolandiricilik_modeli.joblib"


def nihai_model_olustur():
    """
    Optimizasyon sonucunda seçilen parametrelerle
    hibrit sınıflandırma modelini oluşturur.
    """

    model = Pipeline([

        # Kelime ve karakter tabanlı TF-IDF.
        ("tfidf", hibrit_tfidf_olustur()),

        # Optimize edilmiş Linear SVM.
        ("model", LinearSVC(
            C=0.5,
            class_weight="balanced",
            max_iter=10000,
            random_state=42
        ))
    ])

    return model


def nihai_modeli_egit():
    """
    Nihai modeli eğitim verisiyle eğitir.
    """

    print("Eğitim verisi yükleniyor...")

    # Test verisi eğitime dahil edilmez.
    df = veri_yukle("train")

    X = df["text"]
    y = df["label_id"]

    print(f"Toplam eğitim mesajı: {len(X)}")

    # Model oluşturulur.
    model = nihai_model_olustur()

    print("Hibrit TF-IDF ve Linear SVM eğitiliyor...")

    # Model eğitilir.
    model.fit(X, y)

    print("Model eğitimi tamamlandı.")

    return model


def modeli_kaydet(model):
    """
    Eğitilmiş modeli ve TF-IDF bileşenlerini
    aynı dosya içerisinde kaydeder.
    """

    MODEL_DIZINI.mkdir(
        parents=True,
        exist_ok=True
    )

    # Modeli sıkıştırarak kaydeder.
    joblib.dump(
        model,
        MODEL_YOLU,
        compress=3
    )

    # Dosya boyutunu hesaplar.
    dosya_boyutu = MODEL_YOLU.stat().st_size / (1024 * 1024)

    print("\nModel başarıyla kaydedildi.")
    print(f"Dosya yolu: {MODEL_YOLU}")
    print(f"Dosya boyutu: {dosya_boyutu:.2f} MB")


def modeli_yukle():
    """
    Proje tarafından kaydedilen modeli yükler.
    """

    if not MODEL_YOLU.is_file():
        raise FileNotFoundError(
            "Eğitilmiş model bulunamadı."
        )

    return joblib.load(MODEL_YOLU)


def main():
    """Eğitim ve kayıt işlemlerini yönetir."""

    print("=" * 60)
    print("NIHAI MODEL EGITIMI")
    print("=" * 60)

    model = nihai_modeli_egit()

    modeli_kaydet(model)

    # Kaydedilen modelin tekrar yüklenmesini kontrol eder.
    yuklenen_model = modeli_yukle()

    # Kayıt öncesi ve sonrası tahminleri karşılaştırır.
    ornekler = [
        "Yarın saat 10'da buluşalım.",
        "Hesabınız için doğrulama işlemi gerekmektedir."
    ]

    ilk_tahminler = model.predict(ornekler)
    son_tahminler = yuklenen_model.predict(ornekler)

    if not (ilk_tahminler == son_tahminler).all():
        raise RuntimeError("Model kayıt doğrulaması başarısız.")

    print("Model kayıt ve yükleme testi başarılı.")


if __name__ == "__main__":
    main()