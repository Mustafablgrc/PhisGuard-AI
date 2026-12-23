import pandas as pd

from sklearn.base import clone
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.model_selection import (
    StratifiedGroupKFold,
    cross_val_predict
)
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from src.veri import veri_yukle, metin_temizle, PROJE_DIZINI
from src.model import tfidf_olustur, modelleri_olustur


def karakter_tfidf_olustur():
    """
    Karakter tabanlı TF-IDF nesnesi oluşturur.
    """

    return TfidfVectorizer(
        preprocessor=metin_temizle,
        analyzer="char_wb",
        ngram_range=(3, 5),
        min_df=2,
        max_features=40000,
        sublinear_tf=True,
        lowercase=False
    )


def hibrit_tfidf_olustur():
    """
    Kelime ve karakter özelliklerini birleştirir.
    """

    return FeatureUnion([
        ("kelime", tfidf_olustur()),
        ("karakter", karakter_tfidf_olustur())
    ])


def deneyleri_calistir():
    """
    Dokuz farklı model yapılandırmasını
    şablon bazlı çapraz doğrulama ile karşılaştırır.
    """

    # Yalnızca eğitim verisi kullanılır.
    df = veri_yukle("train")

    X = df["text"]
    y = df["label_id"]

    # Mesajların üretildiği şablonlar.
    gruplar = df["template_id"]

    # Beş katlı şablon bazlı çapraz doğrulama.
    cv = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    # Bütün modeller aynı bölümlerle değerlendirilir.
    bolumler = list(cv.split(X, y, groups=gruplar))

    # Özellik çıkarma yöntemleri.
    yontemler = {
        "Kelime": tfidf_olustur(),
        "Karakter": karakter_tfidf_olustur(),
        "Hibrit": hibrit_tfidf_olustur()
    }

    # Mevcut üç algoritmayı kullanır.
    modeller = modelleri_olustur()

    sonuclar = []
    deney_no = 0

    for yontem_adi, yontem in yontemler.items():

        for model_adi, model in modeller.items():

            deney_no += 1

            print(
                f"\n[{deney_no}/9] "
                f"{yontem_adi} - {model_adi}"
            )

            # Özellik çıkarımı ve sınıflandırma zinciri.
            pipeline = Pipeline([
                ("tfidf", clone(yontem)),
                ("model", clone(model))
            ])

            # Her mesaj, kendi şablonunu eğitimde
            # görmemiş bir model tarafından tahmin edilir.
            tahminler = cross_val_predict(
                pipeline,
                X,
                y,
                cv=bolumler,
                n_jobs=1
            )

            # Başarı metriklerini hesaplar.
            accuracy = accuracy_score(y, tahminler)

            precision = precision_score(
                y, tahminler, zero_division=0
            )

            recall = recall_score(
                y, tahminler, zero_division=0
            )

            f1 = f1_score(
                y, tahminler, zero_division=0
            )

            # İki sınıfın F1 skoruna eşit ağırlık verir.
            macro_f1 = f1_score(
                y,
                tahminler,
                average="macro",
                zero_division=0
            )

            # Karışıklık matrisi.
            tn, fp, fn, tp = confusion_matrix(
                y,
                tahminler,
                labels=[0, 1]
            ).ravel()

            yanlis_alarm_orani = fp / (fp + tn)

            sonuclar.append({
                "Yontem": yontem_adi,
                "Model": model_adi,
                "Accuracy": accuracy * 100,
                "Precision": precision * 100,
                "Recall": recall * 100,
                "F1": f1 * 100,
                "Macro F1": macro_f1 * 100,
                "FPR": yanlis_alarm_orani * 100,
                "FP": fp,
                "FN": fn
            })

            print(f"Accuracy: %{accuracy * 100:.2f}")
            print(f"Macro F1: %{macro_f1 * 100:.2f}")
            print(f"Yanlış alarm: {fp}")
            print(f"Kaçırılan dolandırıcılık: {fn}")

    # Sonuçları tabloya dönüştürür.
    tablo = pd.DataFrame(sonuclar)

    # Macro F1 skoruna göre sıralar.
    tablo = tablo.sort_values(
        by="Macro F1",
        ascending=False
    ).reset_index(drop=True)

    print("\n" + "=" * 115)
    print("V2 MODEL KARŞILAŞTIRMA SONUÇLARI")
    print("=" * 115)

    print(tablo.round(2).to_string(index=False))

    # Sonuçları kaydeder.
    rapor_dizini = PROJE_DIZINI / "reports"
    rapor_dizini.mkdir(exist_ok=True)

    tablo.to_csv(
        rapor_dizini / "v2_deney_sonuclari.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nDeney sonuçları kaydedildi.")

    return tablo


if __name__ == "__main__":
    deneyleri_calistir()