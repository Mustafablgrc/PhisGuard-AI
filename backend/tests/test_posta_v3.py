from base64 import urlsafe_b64encode
from src.posta_risk import incele


def ornek(metin="", sonuc="mx.google.com; dmarc=pass; spf=pass; dkim=pass"):
    return {
        "mimeType": "text/plain",
        "body": {"data": urlsafe_b64encode(metin.encode()).decode()},
        "headers": [
            {"name": "From", "value": "test@ornek.example"},
            {"name": "Authentication-Results", "value": sonuc},
        ],
    }


def test_dusuk():
    assert incele(ornek("https://ornek.example"), -0.3)[0] == "Düşük"


def test_skor_korunur():
    assert incele(ornek(), 0.01)[0] == "Orta"


def test_baslik_yok():
    assert incele(ornek(sonuc=""), -0.3)[0] == "Orta"


def test_baska_sunucu():
    assert (
        incele(ornek(sonuc="mail.example; dmarc=pass"), -0.3)[1]["dmarc"] == "belirsiz"
    )


def test_cakisma():
    p = ornek()
    p["headers"].append(p["headers"][1])
    assert incele(p, -0.1)[1]["spf"] == "belirsiz"


def test_ip():
    assert incele(ornek("https://192.0.2.1/x"), -0.2)[0] == "Yüksek"


def test_dmarc():
    assert incele(ornek(sonuc="mx.google.com; dmarc=fail"), -0.1)[0] == "Yüksek"


def test_html_hedef():
    p = ornek()
    html = ornek('<a href="https://baska.example/yol">incele</a>')
    html["mimeType"] = "text/html"
    p.update(mimeType="multipart/alternative", parts=[ornek("metin"), html])
    assert incele(p, -0.3)[3] == ["baska.example"]
