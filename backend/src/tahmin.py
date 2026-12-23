from src.egitim import modeli_yukle


def mesaj_analiz_et(model, mesaj: str) -> dict:
    """
    Verilen mesajı eğitilmiş model ile analiz eder.
    """

    # Geçersiz mesajları kontrol eder.
    if not isinstance(mesaj, str) or not mesaj.strip():
        raise ValueError("Geçerli bir mesaj girilmelidir.")

    # Modelin karar skorunu hesaplar.
    skor = float(model.decision_function([mesaj])[0])

    # Linear SVM karar sınırına göre sınıflandırır.
    tahmin = int(skor > 0)

    # Tahmin sonucunu hazırlar.
    sonuc = {
        "mesaj": mesaj,
        "tahmin": tahmin,
        "etiket": (
            "Dolandırıcılık Şüphesi"
            if tahmin == 1
            else "Normal Mesaj"
        ),
        "karar_skoru": round(skor, 4)
    }

    return sonuc


def main():
    """
    Terminal üzerinden canlı mesaj analizi yapar.
    """

    print("=" * 60)
    print("YAPAY ZEKA DESTEKLI DOLANDIRICILIK TESPİT SİSTEMİ")
    print("=" * 60)

    # Eğitilmiş modeli yalnızca bir kez yükler.
    model = modeli_yukle()

    print("\nModel başarıyla yüklendi.")
    print("Çıkmak için 'q' yazınız.")

    while True:

        mesaj = input("\nAnaliz edilecek mesajı giriniz: ")

        # Programdan çıkış kontrolü.
        if mesaj.strip().lower() == "q":
            print("Program sonlandırıldı.")
            break

        try:
            sonuc = mesaj_analiz_et(model, mesaj)

            print("\n" + "-" * 60)
            print("ANALIZ SONUCU")
            print("-" * 60)

            print(f"Tahmin: {sonuc['etiket']}")
            print(f"Karar skoru: {sonuc['karar_skoru']}")

            if sonuc["tahmin"] == 1:
                print("UYARI: Mesaj şüpheli olarak değerlendirildi.")
            else:
                print("Model dolandırıcılık şüphesi tespit etmedi.")

            print("-" * 60)

        except ValueError as hata:
            print(f"Hata: {hata}")


if __name__ == "__main__":
    main()