import pytest
import pandas as pd

from src.veri import (
    veri_yukle,
    veri_kontrol,
    metin_temizle,
    veri_hazirla
)


def test_turkce_karakter():
    """Türkçe büyük harf dönüşümünü kontrol eder."""

    sonuc = metin_temizle("İSTANBUL IĞDIR")

    assert sonuc == "istanbul ığdır"


def test_url_temizleme():
    """Bağlantıların standartlaştırılmasını kontrol eder."""

    sonuc = metin_temizle("Detaylar https://example.com")

    assert sonuc == "detaylar url_baglantisi"


def test_protokolsuz_url():
    """Protokol içermeyen bağlantıları kontrol eder."""

    sonuc = metin_temizle("Detaylar example.com")

    assert sonuc == "detaylar url_baglantisi"


def test_sayi_temizleme():
    """Sayısal ifadelerin dönüşümünü kontrol eder."""

    sonuc = metin_temizle("500 TL ödeme")

    assert sonuc == "sayi tl ödeme"


def test_bosluk_temizleme():
    """Gereksiz boşlukları kontrol eder."""

    sonuc = metin_temizle("   Merhaba    dünya   ")

    assert sonuc == "merhaba dünya"


def test_bos_mesaj():
    """Boş mesaj kontrolü."""

    with pytest.raises(ValueError):
        metin_temizle("   ")


def test_gecersiz_metin():
    """Geçersiz veri tipi kontrolü."""

    with pytest.raises(TypeError):
        metin_temizle(12345)


def test_gecersiz_veri_turu():
    """Geçersiz veri seti türünü kontrol eder."""

    with pytest.raises(ValueError):
        veri_yukle("gecersiz")


def test_eksik_sutun():
    """Eksik sütun kontrolü."""

    df = pd.DataFrame({
        "text": ["Merhaba"]
    })

    with pytest.raises(ValueError):
        veri_kontrol(df)


def test_gecersiz_etiket():
    """Geçersiz sınıf etiketi kontrolü."""

    df = pd.DataFrame({
        "text": ["Merhaba"],
        "label_id": [5]
    })

    with pytest.raises(ValueError):
        veri_kontrol(df)


def test_veri_hazirlama():
    """Mesajların ve etiketlerin hazırlanmasını kontrol eder."""

    df = pd.DataFrame({
        "text": ["Merhaba", "100 TL kazandınız"],
        "label_id": [0, 1]
    })

    X, y = veri_hazirla(df)

    assert len(X) == 2
    assert len(y) == 2
    assert X.iloc[0] == "merhaba"
    assert X.iloc[1] == "sayi tl kazandınız"
    assert y.tolist() == [0, 1]


@pytest.mark.parametrize(
    "uzanti",
    [
        "vip",
        "support",
        "cfd",
        "store",
        "buzz",
        "icu",
        "help"
    ]
)
def test_farkli_url_uzantilari(uzanti):
    """Farklı alan adı uzantılarını kontrol eder."""

    mesaj = f"Detaylar example.{uzanti}/bilgi"

    sonuc = metin_temizle(mesaj)

    assert sonuc == "detaylar url_baglantisi"


def test_tarih_url_olmamali():
    """Tarihlerin URL olarak algılanmasını engelleme testi."""

    sonuc = metin_temizle("Toplantı 23.12.2026 tarihinde")

    assert "url_baglantisi" not in sonuc


def test_normal_metin_url_olmamali():
    """Normal mesajların URL olarak algılanma kontrolü."""

    sonuc = metin_temizle("Merhaba. Bugün nasılsın?")

    assert "url_baglantisi" not in sonuc