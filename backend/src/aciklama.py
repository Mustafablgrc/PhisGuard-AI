import numpy as np

from src.egitim import modeli_yukle


def tahmini_acikla(model, mesaj: str, adet: int = 5) -> dict:
    """
    Linear SVM modelinin kararına katkıda bulunan
    kelime ve karakter özelliklerini hesaplar.
    """

    if not isinstance(mesaj, str) or not mesaj.strip():
        raise ValueError("Geçerli bir mesaj girilmelidir.")

    if adet < 1:
        raise ValueError("Özellik sayısı pozitif olmalıdır.")

    # Pipeline içerisindeki bileşenleri alıyoruz.
    tfidf = model.named_steps["tfidf"]
    siniflandirici = model.named_steps["model"]

    # Mesajı sayısal özelliklere dönüştürüyoruz.
    mesaj_vektoru = tfidf.transform([mesaj]).tocsr()

    # Özellik isimlerini alıyoruz.
    ozellik_isimleri = tfidf.get_feature_names_out()

    # Modelin öğrendiği ağırlıkları alıyoruz.
    agirliklar = siniflandirici.coef_[0]

    # Modelin sabit terimini alıyoruz.
    sabit_terim = float(siniflandirici.intercept_[0])

    # Özelliklerin katkılarını saklayacak listeler.
    supheli_ifadeler = []
    normal_ifadeler = []

    karakter_katkisi = 0.0
    kelime_katkisi = 0.0

    # Yalnızca mesajda bulunan özellikleri inceliyoruz.
    for indeks, deger in zip(
        mesaj_vektoru.indices,
        mesaj_vektoru.data
    ):

        ozellik = ozellik_isimleri[indeks]

        # Özelliğin karar skoruna katkısını hesaplıyoruz.
        katki = float(deger * agirliklar[indeks])

        # Kelime tabanlı özellikleri inceliyoruz.
        if ozellik.startswith("kelime__"):

            kelime = ozellik.removeprefix("kelime__")

            kelime_katkisi += katki

            if katki > 0:
                supheli_ifadeler.append((kelime, katki))

            elif katki < 0:
                normal_ifadeler.append((kelime, katki))

        # Karakter tabanlı özelliklerin katkılarını topluyoruz.
        elif ozellik.startswith("karakter__"):

            karakter_katkisi += katki

    # Şüpheli ifadeleri etki büyüklüğüne göre sıralıyoruz.
    supheli_ifadeler.sort(
        key=lambda x: x[1],
        reverse=True
    )

    # Normal ifadeleri etki büyüklüğüne göre sıralıyoruz.
    normal_ifadeler.sort(
        key=lambda x: x[1]
    )

    # Modelin gerçek karar skorunu alıyoruz.
    karar_skoru = float(
        model.decision_function([mesaj])[0]
    )

    # Hesapladığımız katkıların toplamını buluyoruz.
    hesaplanan_skor = (
        kelime_katkisi +
        karakter_katkisi +
        sabit_terim
    )

    # Açıklamanın matematiksel doğruluğunu kontrol ediyoruz.
    if not np.isclose(karar_skoru, hesaplanan_skor):
        raise RuntimeError(
            "Hesaplanan katkılar karar skoruyla uyuşmuyor."
        )

    return {
        "supheli_ifadeler": supheli_ifadeler[:adet],
        "normal_ifadeler": normal_ifadeler[:adet],
        "kelime_katkisi": kelime_katkisi,
        "karakter_katkisi": karakter_katkisi,
        "sabit_terim": sabit_terim,
        "karar_skoru": karar_skoru,
        "hesaplanan_skor": hesaplanan_skor
    }


def main():
    """
    Açıklanabilir yapay zekâ modülünü
    terminal üzerinden test eder.
    """

    model = modeli_yukle()

    print("=" * 65)
    print("ACIKLANABILIR YAPAY ZEKA - XAI")
    print("=" * 65)

    while True:

        mesaj = input("\nMesaj giriniz (Çıkış: q): ")

        if mesaj.strip().lower() == "q":
            break

        try:

            sonuc = tahmini_acikla(model, mesaj)

            print("\nŞÜPHELİ YÖNDE ETKİLEYEN İFADELER")
            print("-" * 45)

            for kelime, katki in sonuc["supheli_ifadeler"]:
                print(f"{kelime:<30} {katki:+.5f}")

            print("\nNORMAL YÖNDE ETKİLEYEN İFADELER")
            print("-" * 45)

            for kelime, katki in sonuc["normal_ifadeler"]:
                print(f"{kelime:<30} {katki:+.5f}")

            print("\nMATEMATİKSEL KARAR ANALİZİ")
            print("-" * 45)

            print(
                f"Kelime katkısı: "
                f"{sonuc['kelime_katkisi']:+.5f}"
            )

            print(
                f"Karakter katkısı: "
                f"{sonuc['karakter_katkisi']:+.5f}"
            )

            print(
                f"Sabit terim: "
                f"{sonuc['sabit_terim']:+.5f}"
            )

            print(
                f"Hesaplanan skor: "
                f"{sonuc['hesaplanan_skor']:+.5f}"
            )

            print(
                f"Model karar skoru: "
                f"{sonuc['karar_skoru']:+.5f}"
            )

            if sonuc["karar_skoru"] > 0:
                print("\nTAHMİN: Dolandırıcılık Şüphesi")
            else:
                print("\nTAHMİN: Normal Mesaj")

            print("=" * 65)

        except ValueError as hata:
            print(f"Hata: {hata}")


if __name__ == "__main__":
    main()