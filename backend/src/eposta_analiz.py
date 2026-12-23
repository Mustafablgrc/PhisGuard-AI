"""PhisGuard AI • Proje kökünde python -m src.eposta_analiz"""
from base64 import urlsafe_b64decode
from email.message import Message
from html.parser import HTMLParser

from src.gmail import gmail_baglan
from src.egitim import modeli_yukle
from src.tahmin import mesaj_analiz_et


class HtmlMetni(HTMLParser):
    """HTML'yi çalıştırmadan metin ve bağlantı hedeflerini çıkarır."""

    def __init__(self):
        super().__init__()
        self.parcalar = []
        self.gizli = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "head", "template"}:
            self.gizli += 1
        if not self.gizli and tag == "a":
            adres = (dict(attrs).get("href") or "").strip()
            if adres.lower().startswith(("https://", "http://")):
                self.parcalar.append(adres)

    def handle_endtag(self, tag):
        if tag in {"script", "style", "head", "template"}:
            self.gizli = max(0, self.gizli - 1)

    def handle_data(self, data):
        if not self.gizli:
            self.parcalar.append(data)


def baslik(parca, ad):
    return next((h["value"] for h in parca.get("headers", [])
                 if h["name"].lower() == ad.lower()), "")


def govde(parca):
    tur = parca.get("mimeType", "").lower()
    if parca.get("filename") or baslik(parca, "Content-Disposition").lower().startswith("attachment"):
        return ""
    if tur.startswith("multipart/"):
        alt = parca.get("parts", [])
        if tur == "multipart/alternative":
            # Aynı metni iki kez saymamak için düz metne öncelik ver.
            for p in sorted(alt, key=lambda x: x.get("mimeType") != "text/plain"):
                yazi = govde(p)
                if yazi.strip():
                    return yazi
            return ""
        return " ".join(govde(p) for p in alt)
    if tur not in {"text/plain", "text/html"}:
        return ""
    veri = parca.get("body", {}).get("data", "")
    if not veri:
        return ""
    ham = urlsafe_b64decode(veri + "=" * (-len(veri) % 4))
    bilgi = Message()
    bilgi["Content-Type"] = baslik(parca, "Content-Type")
    try:
        yazi = ham.decode(bilgi.get_content_charset() or "utf-8", errors="replace")
    except LookupError:
        yazi = ham.decode("utf-8", errors="replace")
    if tur == "text/html":
        okuyucu = HtmlMetni()
        okuyucu.feed(yazi)
        okuyucu.close()
        return " ".join(okuyucu.parcalar)
    return yazi


def gelen_kutusu_analiz(servis, model, adet=10):
    """Yalnızca sıra, sınıf ve skor döndürür. E-posta metni kaydedilmez."""
    if not 1 <= adet <= 50:
        raise ValueError("1 ile 50 arasında bir sayı seçin.")
    api = servis.users().messages()
    liste = api.list(userId="me", labelIds=["INBOX"], maxResults=adet).execute()
    satirlar = []
    for sira, kayit in enumerate(liste.get("messages", []), 1):
        satir = {"sira": sira, "durum": "Atlandı", "skor": None}
        try:
            parca = api.get(userId="me", id=kayit["id"], format="full",
                            fields="payload").execute()["payload"]
            icerik = " ".join(govde(parca).split())
            if icerik:
                metin = (baslik(parca, "Subject") + " " + icerik).strip()
                tahmin = mesaj_analiz_et(model, metin[:10000])
                satir["skor"] = float(tahmin["karar_skoru"])
                satir["durum"] = "Şüpheli" if tahmin["tahmin"] == 1 else "Normal"
            else:
                satir["durum"] = "Atlandı (okunabilir gövde yok)"
        except Exception as hata:
            # Hata ayrıntıları kişisel bilgi veya Gmail kimliği içerebilir.
            satir["durum"] = f"Atlandı ({type(hata).__name__})"
        satirlar.append(satir)
    return satirlar


def main():
    try:
        model = modeli_yukle()
        with gmail_baglan() as servis:
            satirlar = gelen_kutusu_analiz(servis, model)
    except Exception as hata:
        print(f"Tarama başlatılamadı ({type(hata).__name__}). Modeli ve Gmail bağlantısını kontrol edin.")
        return 1
    for s in satirlar:
        skor = "" if s["skor"] is None else f" | Skor {s['skor']:+.4f}"
        print(f"E-posta {s['sira']:02d} | {s['durum']}{skor}")
    normal = sum(s["durum"] == "Normal" for s in satirlar)
    supheli = sum(s["durum"] == "Şüpheli" for s in satirlar)
    print(f"Normal: {normal} | Şüpheli: {supheli} | Atlanan: {len(satirlar)-normal-supheli}")
    print("Tahminler hatalı olabilir. Skor bir olasılık değildir.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
