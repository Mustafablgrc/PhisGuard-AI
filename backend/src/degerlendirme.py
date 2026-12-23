import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from src.veri import veri_kontrol


def modelleri_degerlendir(modeller: dict, veri: pd.DataFrame) -> pd.DataFrame:
    """
    Eğitilmiş modellerin performanslarını hesaplar
    ve karşılaştırma tablosu oluşturur.
    """

    # Veri bütünlüğünü kontrol eder.
    veri_kontrol(veri)

    # Mesajlar ve gerçek etiketler.
    X = veri["text"]
    y_gercek = veri["label_id"]

    sonuclar = []

    # Her modeli ayrı ayrı değerlendirir.
    for model_adi, model in modeller.items():

        # Modelin tahminlerini alır.
        y_tahmin = model.predict(X)

        # Başarı metriklerini hesaplar.
        accuracy = accuracy_score(y_gercek, y_tahmin)

        precision = precision_score(
            y_gercek, y_tahmin, zero_division=0
        )

        recall = recall_score(
            y_gercek, y_tahmin, zero_division=0
        )

        f1 = f1_score(
            y_gercek, y_tahmin, zero_division=0
        )

        # Karışıklık matrisini oluşturur.
        tn, fp, fn, tp = confusion_matrix(
            y_gercek,
            y_tahmin,
            labels=[0, 1]
        ).ravel()

        # Sonuçları listeye ekler.
        sonuclar.append({
            "Model": model_adi,
            "Accuracy (%)": accuracy * 100,
            "Precision (%)": precision * 100,
            "Recall (%)": recall * 100,
            "F1-Score (%)": f1 * 100,
            "TN": tn,
            "FP": fp,
            "FN": fn,
            "TP": tp
        })

    # Sonuçları tabloya dönüştürür.
    sonuc_tablosu = pd.DataFrame(sonuclar)

    # F1 skoruna göre büyükten küçüğe sıralar.
    sonuc_tablosu = sonuc_tablosu.sort_values(
        by="F1-Score (%)",
        ascending=False
    )

    return sonuc_tablosu.reset_index(drop=True)

def hata_analizi(modeller: dict, veri: pd.DataFrame) -> pd.DataFrame:
    """
    Modellerin yanlış sınıflandırdığı mesajları
    ve hata türlerini belirler.
    """

    veri_kontrol(veri)

    hatalar = []

    for model_adi, model in modeller.items():

        # Modelin tahminlerini gerçekleştirir.
        tahminler = model.predict(veri["text"])

        # Gerçek etiketlerle tahminleri karşılaştırır.
        yanlis_maskesi = veri["label_id"] != tahminler

        # Yanlış tahmin edilen kayıtları seçer.
        yanlislar = veri.loc[yanlis_maskesi].copy()

        yanlislar["model"] = model_adi

        yanlislar["tahmin"] = tahminler[yanlis_maskesi]

        # Hata türünü belirler.
        yanlislar["hata_turu"] = yanlislar["label_id"].map({
            0: "Yanlış Alarm (FP)",
            1: "Kaçırılan Dolandırıcılık (FN)"
        })

        hatalar.append(
            yanlislar[[
                "model",
                "id",
                "text",
                "channel",
                "scenario",
                "label_id",
                "tahmin",
                "hata_turu"
            ]]
        )

    return pd.concat(hatalar, ignore_index=True)