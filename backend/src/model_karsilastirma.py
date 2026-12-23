from src.veri import veri_yukle, PROJE_DIZINI
from src.model import modelleri_egit
from src.degerlendirme import (
    modelleri_degerlendir,
    hata_analizi
)


def main():
    """Projenin ana çalışma akışını yönetir."""

    print("=" * 70)
    print("TÜRKÇE DOLANDIRICILIK MESAJI TESPİT SİSTEMİ")
    print("=" * 70)

    # Veri setlerini yükler.
    egitim_verisi = veri_yukle("train")
    dogrulama_verisi = veri_yukle("validation")

    print(f"Eğitim mesajı: {len(egitim_verisi)}")
    print(f"Doğrulama mesajı: {len(dogrulama_verisi)}")

    # Modelleri eğitir.
    modeller = modelleri_egit(egitim_verisi)

    # Başarı metriklerini hesaplar.
    sonuclar = modelleri_degerlendir(
        modeller,
        dogrulama_verisi
    )

    print("\nMODEL KARŞILAŞTIRMA SONUÇLARI")
    print("=" * 110)
    print(sonuclar.round(2).to_string(index=False))

    # Yanlış tahminleri belirler.
    hatalar = hata_analizi(modeller, dogrulama_verisi)

    print("\nYANLIŞ TAHMİN ANALİZİ")
    print("=" * 80)

    for _, satir in hatalar.iterrows():

        print(f"\nModel: {satir['model']}")
        print(f"Hata türü: {satir['hata_turu']}")
        print(f"Kanal: {satir['channel']}")
        print(f"Senaryo: {satir['scenario']}")
        print(f"Mesaj: {satir['text']}")
        print("-" * 80)

    # Sonuçları rapor klasörüne kaydeder.
    rapor_dizini = PROJE_DIZINI / "reports"
    rapor_dizini.mkdir(exist_ok=True)

    sonuclar.round(4).to_csv(
        rapor_dizini / "model_sonuclari.csv",
        index=False,
        encoding="utf-8-sig"
    )

    hatalar.to_csv(
        rapor_dizini / "yanlis_tahminler.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nRaporlar başarıyla kaydedildi.")


if __name__ == "__main__":
    main()