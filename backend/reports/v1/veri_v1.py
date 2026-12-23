import re
import unicodedata
from pathlib import Path

import pandas as pd


# Projenin ana klasörünü belirler.
PROJE_DIZINI = Path(__file__).resolve().parent.parent

# Veri setlerinin bulunduğu klasör.
VERI_DIZINI = PROJE_DIZINI / "data"


def veri_yukle(veri_turu: str) -> pd.DataFrame:
    """
    Belirtilen veri setini yükler ve kontrol eder.

    Geçerli değerler: train, validation, test
    """

    gecerli_turler = {"train", "validation", "test"}

    if veri_turu not in gecerli_turler:
        raise ValueError("Geçersiz veri seti türü.")

    dosya_yolu = VERI_DIZINI / f"{veri_turu}.parquet"

    # Dosyanın mevcut olup olmadığını kontrol eder.
    if not dosya_yolu.is_file():
        raise FileNotFoundError(
            f"Veri dosyası bulunamadı: {dosya_yolu}"
        )

    df = pd.read_parquet(dosya_yolu)

    veri_kontrol(df)

    return df


def veri_kontrol(df: pd.DataFrame) -> None:
    """
    Veri setinin model eğitimi için gerekli
    temel koşulları sağlayıp sağlamadığını kontrol eder.
    """

    if df.empty:
        raise ValueError("Veri seti boş.")

    gerekli_sutunlar = {"text", "label_id"}

    eksik_sutunlar = gerekli_sutunlar - set(df.columns)

    if eksik_sutunlar:
        raise ValueError(
            f"Eksik sütunlar: {eksik_sutunlar}"
        )

    # Eksik mesaj ve etiket kontrolü.
    if df[["text", "label_id"]].isnull().any().any():
        raise ValueError("Eksik mesaj veya etiket bulundu.")

    # Boş mesaj kontrolü.
    if df["text"].str.strip().eq("").any():
        raise ValueError("Boş mesaj bulundu.")

    # Etiketler yalnızca 0 veya 1 olabilir.
    if not df["label_id"].isin([0, 1]).all():
        raise ValueError("Geçersiz sınıf etiketi bulundu.")


def metin_temizle(metin: str) -> str:
    """
    Mesajı makine öğrenmesi için standart hale getirir.
    """

    if not isinstance(metin, str):
        raise TypeError("Mesaj metin türünde olmalıdır.")

    if not metin.strip():
        raise ValueError("Mesaj boş olamaz.")

    # Unicode karakterlerini standartlaştırır.
    metin = unicodedata.normalize("NFC", metin)

    # HTTP, HTTPS ve WWW ile başlayan bağlantıları temizler.
    metin = re.sub(
        r"(?:https?://|www\.)\S+",
        " url_baglantisi ",
        metin,
        flags=re.IGNORECASE
    )

    # Protokol içermeyen alan adlarını tespit eder.
    # Sabit bir alan adı uzantısı listesine bağlı değildir.
    metin = re.sub(
        r"(?<![\w@.-])"
        r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+"
        r"[a-z]{2,63}"
        r"(?![\w-]|\.[\w-])"
        r"(?::\d+)?"
        r"(?:[/?#]\S*)?",
        " url_baglantisi ",
        metin,
        flags=re.IGNORECASE
    )

    # Türkçe karakterlere uygun küçük harf dönüşümü.
    metin = metin.replace("İ", "i").replace("I", "ı")
    metin = metin.lower()

    # Sayısal ifadeleri standartlaştırır.
    metin = re.sub(r"\d+", " sayi ", metin)

    # Gereksiz boşlukları temizler.
    metin = re.sub(r"\s+", " ", metin).strip()

    return metin
    

    # Protokol içermeyen yaygın alan adlarını standartlaştırır.
    metin = re.sub(
        r"\b(?:[a-z0-9-]+\.)+"
        r"(?:com|net|org|tr|xyz|info|site|online|sbs|"
        r"top|click|co|io|biz|app|me|shop|live|link)"
        r"\b(?:[/?#]\S*)?",
        " url_baglantisi ",
        metin
    )

    # Sayısal ifadeleri standartlaştırır.
    metin = re.sub(r"\d+", " sayi ", metin)

    # Gereksiz boşlukları ve satır sonlarını temizler.
    metin = re.sub(r"\s+", " ", metin).strip()

    return metin


def veri_hazirla(df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """
    Mesajları temizler ve giriş verileri ile
    hedef etiketlerini ayrı olarak döndürür.
    """

    veri_kontrol(df)

    # Modelin inceleyeceği mesajlar.
    X = df["text"].apply(metin_temizle)

    # Modelin öğrenmeye çalışacağı sınıflar.
    y = df["label_id"].copy()

    return X, y