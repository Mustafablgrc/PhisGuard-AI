import numpy as np
import pandas as pd

from itertools import product

from sklearn.svm import LinearSVC
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from src.veri import veri_yukle, PROJE_DIZINI
from src.deney import hibrit_tfidf_olustur


def optimizasyon_yap():
    """
    Hibrit TF-IDF ve Linear SVM modeli için
    farklı hiperparametreleri karşılaştırır.
    """

    # Yalnızca eğitim verisini kullanıyoruz.
    df = veri_yukle("train")

    X = df["text"]
    y = df["label_id"].to_numpy()
    gruplar = df["template_id"]

    # Denenecek C değerleri.
    c_degerleri = [0.01, 0.1, 0.5, 1, 2, 5, 10]

    # Sınıf ağırlığı seçenekleri.
    sinif_agirliklari = [None, "balanced"]

    # Bütün parametre kombinasyonlarını oluşturuyoruz.
    kombinasyonlar = list(
        product(c_degerleri, sinif_agirliklari)
    )

    # Önceki deneyle aynı çapraz doğrulama ayarları.
    cv = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    # Her kombinasyonun tahminlerini saklıyoruz.
    tahminler = {
        kombinasyon: np.full(len(y), -1, dtype=int)
        for kombinasyon in kombinasyonlar
    }

    # Her turun Macro F1 değerlerini saklıyoruz.
    tur_skorlari = {
        kombinasyon: []
        for kombinasyon in kombinasyonlar
    }

    print("=" * 70)
    print("HIPERPARAMETRE OPTIMIZASYONU")
    print("=" * 70)

    print(f"Toplam kombinasyon: {len(kombinasyonlar)}")
    print(f"Toplam eğitim: {len(kombinasyonlar) * 5}")

    egitim_no = 0

    # Beş katlı çapraz doğrulama.
    for tur, (egitim_idx, kontrol_idx) in enumerate(
        cv.split(X, y, groups=gruplar),
        start=1
    ):

        print(f"\n--- CAPRAZ DOGRULAMA TURU {tur}/5 ---")

        # Eğitim ve kontrol mesajlarını ayırıyoruz.
        X_egitim = X.iloc[egitim_idx]
        X_kontrol = X.iloc[kontrol_idx]

        y_egitim = y[egitim_idx]
        y_kontrol = y[kontrol_idx]

        # Şablonların birbirine karışmadığını kontrol ediyoruz.
        egitim_sablonlari = set(gruplar.iloc[egitim_idx])
        kontrol_sablonlari = set(gruplar.iloc[kontrol_idx])

        if egitim_sablonlari & kontrol_sablonlari:
            raise ValueError("Ortak şablon tespit edildi.")

        # Hibrit TF-IDF nesnesini oluşturuyoruz.
        tfidf = hibrit_tfidf_olustur()

        # Sözlük yalnızca bu turun eğitim verisinden öğrenilir.
        X_egitim_tfidf = tfidf.fit_transform(X_egitim)

        # Kontrol verisini aynı sözlükle dönüştürüyoruz.
        X_kontrol_tfidf = tfidf.transform(X_kontrol)

        # Her parametre kombinasyonunu deniyoruz.
        for c, agirlik in kombinasyonlar:

            egitim_no += 1

            print(
                f"[{egitim_no}/70] "
                f"C={c}, class_weight={agirlik}"
            )

            # Linear SVM modelini oluşturuyoruz.
            model = LinearSVC(
                C=c,
                class_weight=agirlik,
                max_iter=10000,
                random_state=42
            )

            # Modeli eğitiyoruz.
            model.fit(X_egitim_tfidf, y_egitim)

            # Kontrol mesajlarını tahmin ediyoruz.
            tahmin = model.predict(X_kontrol_tfidf)

            # Tahminleri orijinal satır konumlarına kaydediyoruz.
            tahminler[(c, agirlik)][kontrol_idx] = tahmin

            # Bu turun Macro F1 skorunu hesaplıyoruz.
            tur_f1 = f1_score(
                y_kontrol,
                tahmin,
                labels=[0, 1],
                average="macro",
                zero_division=0
            )

            tur_skorlari[(c, agirlik)].append(tur_f1)

    sonuclar = []

    # Bütün kombinasyonların performansını hesaplıyoruz.
    for (c, agirlik), tahmin in tahminler.items():

        if np.any(tahmin == -1):
            raise ValueError("Tahmin edilmeyen mesaj bulundu.")

        accuracy = accuracy_score(y, tahmin)

        precision = precision_score(
            y, tahmin, zero_division=0
        )

        recall = recall_score(
            y, tahmin, zero_division=0
        )

        f1 = f1_score(
            y, tahmin, zero_division=0
        )

        macro_f1 = f1_score(
            y,
            tahmin,
            average="macro",
            zero_division=0
        )

        # Karışıklık matrisi.
        tn, fp, fn, tp = confusion_matrix(
            y,
            tahmin,
            labels=[0, 1]
        ).ravel()

        # Yanlış alarm oranı.
        yanlis_alarm_orani = fp / (fp + tn)

        # Turlar arası performans değişkenliği.
        standart_sapma = np.std(
            tur_skorlari[(c, agirlik)]
        )

        sonuclar.append({
            "C": c,
            "Agirlik": str(agirlik),
            "Accuracy": accuracy * 100,
            "Precision": precision * 100,
            "Recall": recall * 100,
            "F1": f1 * 100,
            "Macro F1": macro_f1 * 100,
            "FPR": yanlis_alarm_orani * 100,
            "FP": fp,
            "FN": fn,
            "Std": standart_sapma * 100
        })

    # Sonuçları tablo haline getiriyoruz.
    tablo = pd.DataFrame(sonuclar)

    # Macro F1 değerine göre sıralıyoruz.
    tablo = tablo.sort_values(
        by="Macro F1",
        ascending=False
    ).reset_index(drop=True)

    print("\n" + "=" * 115)
    print("HIPERPARAMETRE OPTIMIZASYON SONUCLARI")
    print("=" * 115)

    print(tablo.round(2).to_string(index=False))

    # En başarılı parametreleri görüntülüyoruz.
    en_iyi = tablo.iloc[0]

    print("\nEN BASARILI PARAMETRELER")
    print("-" * 50)

    print(f"C: {en_iyi['C']}")
    print(f"Sinif agirligi: {en_iyi['Agirlik']}")
    print(f"Accuracy: %{en_iyi['Accuracy']:.2f}")
    print(f"Precision: %{en_iyi['Precision']:.2f}")
    print(f"Recall: %{en_iyi['Recall']:.2f}")
    print(f"Macro F1: %{en_iyi['Macro F1']:.2f}")
    print(f"Yanlis alarm orani: %{en_iyi['FPR']:.2f}")

    # Sonuçları CSV dosyasına kaydediyoruz.
    rapor_dizini = PROJE_DIZINI / "reports"
    rapor_dizini.mkdir(exist_ok=True)

    tablo.to_csv(
        rapor_dizini / "optimizasyon_sonuclari.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nOptimizasyon tamamlandi.")

    return tablo


if __name__ == "__main__":
    optimizasyon_yap()