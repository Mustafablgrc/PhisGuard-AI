
"""Ortak yardımcı fonksiyonların birim testleri."""

import pytest

from src.utils import alan, kayitli_alan, ayni_alan


@pytest.mark.parametrize(
    "girdi, beklenen",
    [
        ("EXAMPLE.COM", "example.com"),
        ("example.com.", "example.com"),
        ("", ""),
        ("bücher.de", "xn--bcher-kva.de")
    ]
)
def test_alan_normalizasyonu(girdi, beklenen):
    """Alan adı normalizasyonunu kontrol eder."""

    assert alan(girdi) == beklenen


@pytest.mark.parametrize(
    "girdi, beklenen",
    [
        ("www.example.com", "example.com"),
        ("mail.example.com", "example.com"),
        ("www.example.co.uk", "example.co.uk"),
        ("mail.example.com.tr", "example.com.tr"),
        ("proje.github.io", "proje.github.io"),
        ("", ""),
        ("localhost", "")
    ]
)
def test_kayitli_alan(girdi, beklenen):
    """Kayıt edilebilir ana alan adını kontrol eder."""

    assert kayitli_alan(girdi) == beklenen


@pytest.mark.parametrize(
    "kaynak, hedef, beklenen",
    [
        ("example.com", "example.com", True),
        ("mail.example.com", "www.example.com", True),
        ("example.com", "example.net", False),
        ("example.com.tr", "mail.example.com.tr", True),
        ("bir.github.io", "iki.github.io", False),
        ("example.com", "", False),
        ("", "example.com", False)
    ]
)
def test_ayni_alan(kaynak, hedef, beklenen):
    """Alan adı karşılaştırma işlemini kontrol eder."""

    assert ayni_alan(kaynak, hedef) == beklenen
