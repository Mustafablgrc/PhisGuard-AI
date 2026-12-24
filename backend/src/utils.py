
"""Proje genelinde kullanılabilecek ortak yardımcı fonksiyonlar."""

import tldextract


def alan(ad: str) -> str:
    """
    Alan adını standart ASCII biçimine dönüştürür.
    """

    try:
        return ad.strip(".").encode("idna").decode("ascii").lower()

    except (UnicodeError, ValueError):
        return ""


# Yerel Public Suffix List kullanılır.
# Ağ isteği gönderilmez ve disk önbelleği oluşturulmaz.
_ayristir = tldextract.TLDExtract(
    suffix_list_urls=(),
    cache_dir=None,
    include_psl_private_domains=True
)


def kayitli_alan(ad: str) -> str:
    """
    Alan adının kayıt edilebilir ana alanını belirler.
    """

    ad = alan(ad)

    if not ad:
        return ""

    sonuc = _ayristir(ad)

    if sonuc.domain and sonuc.suffix:
        return sonuc.domain + "." + sonuc.suffix

    return ""


def ayni_alan(kaynak: str, hedef: str) -> bool:
    """
    İki alan adının aynı kayıt edilebilir
    alan adına ait olup olmadığını kontrol eder.
    """

    if kaynak == hedef:
        return True

    kaynak_kok = kayitli_alan(kaynak)
    hedef_kok = kayitli_alan(hedef)

    return bool(
        kaynak_kok
        and hedef_kok
        and kaynak_kok == hedef_kok
    )
