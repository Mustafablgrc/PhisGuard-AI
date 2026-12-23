"""Yerel, açıklanabilir önceliklendirme. Bağlantılara ağ isteği gönderilmez."""

import re
import ipaddress
from email.utils import parseaddr
from urllib.parse import urlsplit

import tldextract

from src.eposta_analiz import baslik, govde


def alan(ad):
    try:
        return ad.strip(".").encode("idna").decode("ascii").lower()
    except (UnicodeError, ValueError):
        return ""


# Yerel Public Suffix List kopyasını kullan; ağ isteği ve disk önbelleği yok.
# Özel alan adı son eklerini de ayır (örneğin github.io).
_ayristir = tldextract.TLDExtract(
    suffix_list_urls=(), cache_dir=None, include_psl_private_domains=True
)


def kayitli_alan(ad):
    ad = alan(ad)
    if not ad:
        return ""
    sonuc = _ayristir(ad)
    if sonuc.domain and sonuc.suffix:
        return sonuc.domain + "." + sonuc.suffix
    return ""


def ayni_alan(kaynak, hedef):
    if kaynak == hedef:
        return True
    kaynak_kok = kayitli_alan(kaynak)
    hedef_kok = kayitli_alan(hedef)
    return bool(kaynak_kok and hedef_kok and kaynak_kok == hedef_kok)


def kimlik(p):
    # Bunlar başlıkta bildirilen sonuçlardır. Doğrudan imza kontrolü yapılmaz.
    liste = [
        h["value"]
        for h in p.get("headers", [])
        if h["name"].lower() == "authentication-results"
        and re.match(r"^\s*mx\.google\.com\s*;", h["value"], re.I)
    ]
    sonuc = {}
    for ad in ("spf", "dkim", "dmarc"):
        bulunan = set()
        if len(liste) == 1:
            bulunan = set(
                re.findall(
                    r";\s*"
                    + ad
                    + r"\s*=\s*(pass|fail|softfail|neutral|none|temperror|permerror)\b",
                    liste[0].lower(),
                )
            )
        sonuc[ad] = next(iter(bulunan)) if len(bulunan) == 1 else "belirsiz"
    return sonuc


def tum_metinler(p):
    # Model düz metni tercih etse de HTML sürümündeki hedefleri de tara.
    if p.get("filename") or baslik(p, "Content-Disposition").lower().startswith(
        "attachment"
    ):
        return
    if p.get("mimeType", "").startswith("multipart/"):
        for alt in p.get("parts", []):
            yield from tum_metinler(alt)
    elif p.get("mimeType") in ("text/plain", "text/html"):
        yield govde(p)


def incele(p, skor):
    auth = kimlik(p)
    adres = parseaddr(baslik(p, "From"))[1]
    kaynak = alan(adres.rsplit("@", 1)[-1]) if "@" in adres else ""
    hedefler, kritik, notlar = set(), set(), set()
    if auth["dmarc"] == "fail":
        kritik.add("Başlıkta DMARC başarısız görünüyor.")
    if auth["spf"] in ("fail", "softfail") or auth["dkim"] == "fail":
        notlar.add("SPF veya DKIM olumsuz sonuç bildirdi.")
    metin = (baslik(p, "Subject") + " " + " ".join(tum_metinler(p)))[:250000]
    for url in re.findall(r"""(?i)(?:https?://|\bwww\.)[^\s<>"']+""", metin):
        try:
            u = urlsplit(url if "://" in url else "//" + url)
            host = alan(u.hostname or "")
            if not host or "\\" in u.netloc:
                raise ValueError
            if u.username is not None:
                kritik.add("Bağlantı adresinde kullanıcı bilgisi var.")
            try:
                ipaddress.ip_address(host)
            except ValueError:
                pass
            else:
                kritik.add("Bağlantı doğrudan IP adresine gidiyor.")
            if "xn--" in host:
                notlar.add("Uluslararası alan adı var. Yazımı kontrol edin.")
            hedefler.add(host)
        except ValueError:
            notlar.add("Bir bağlantının alan adı ayrıştırılamadı.")
    bilgi = set()
    if kaynak and any(not ayni_alan(kaynak, h) for h in hedefler):
        # Harici hedef tek başına risk kanıtı değildir.
        grup = bilgi if all(v == "pass" for v in auth.values()) and skor <= 0 else notlar
        grup.add(
            "En az bir hedef gönderenle aynı kayıt edilebilir alan adına sahip değil. Bu durum bültenlerde de görülebilir."
        )
    if skor > 0:
        notlar.add("Metin modeli şüphe bildirdi.")
    # Bu üç seviye deneysel inceleme önceliğidir. PASS, model uyarısını iptal etmez.
    if kritik or (skor > 0 and (auth["spf"] == "fail" or auth["dkim"] == "fail")):
        seviye = "Yüksek"
    elif notlar or auth["dmarc"] != "pass" or not kaynak:
        seviye = "Orta"
    else:
        seviye = "Düşük"
    if auth["dmarc"] == "belirsiz" or not kaynak:
        notlar.add("Gönderen alanı veya DMARC sonucu belirlenemedi.")
    return seviye, auth, kaynak, sorted(hedefler), sorted(kritik) + sorted(notlar) + sorted(bilgi)
