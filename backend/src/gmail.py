"""PhisGuard AI • Proje kökünden python -m src.gmail ile çalıştırın."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

KIMLIK = Path(__file__).resolve().parents[1] / "config" / "credentials.json"
# Proje arşivine erişim anahtarı girmesin.
TOKEN = Path(os.getenv("LOCALAPPDATA") or Path.home() / ".config") / "PhisGuardAI" / "token.json"
IZINLER = ["https://www.googleapis.com/auth/gmail.readonly"]


def _kaydet(kimlik):
    TOKEN.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=TOKEN.parent, delete=False) as dosya:
        gecici = Path(dosya.name)
        try:
            dosya.write(kimlik.to_json())
            dosya.close()
            gecici.replace(TOKEN)
        finally:
            dosya.close()
            gecici.unlink(missing_ok=True)


def gmail_baglan():
    """Yerel masaüstü uygulaması için salt okunur Gmail istemcisi."""
    ayar = json.loads(KIMLIK.read_text(encoding="utf-8-sig"))
    istemci = ayar.get("installed", {})
    if not istemci.get("client_id"):
        raise ValueError("Masaüstü OAuth istemcisi gerekli.")
    kimlik = None
    if TOKEN.is_file():
        try:
            onceki = Credentials.from_authorized_user_file(str(TOKEN))
            if onceki.client_id == istemci["client_id"] and set(onceki.scopes or []) == set(IZINLER):
                kimlik = onceki
        except ValueError:
            pass

    if kimlik and not kimlik.valid and kimlik.refresh_token:
        try:
            kimlik.refresh(Request())
        except RefreshError:
            kimlik = None

    if not kimlik or not kimlik.valid:
        akis = InstalledAppFlow.from_client_config(ayar, IZINLER, autogenerate_code_verifier=True)
        kimlik = akis.run_local_server(
            host="127.0.0.1", port=0, timeout_seconds=180,
            authorization_prompt_message="Tarayıcıda test hesabınızla izin ekranını kontrol edin.",
            success_message="Google yaniti alindi. Sonucu terminalde kontrol edin.",
        )
    if set(kimlik.granted_scopes or kimlik.scopes or []) != set(IZINLER):
        raise PermissionError("İzinler beklenen kapsamla uyuşmuyor.")
    _kaydet(kimlik)
    return build("gmail", "v1", credentials=kimlik, cache_discovery=False)


def baglanti_testi():
    # Posta adresi, konu veya mesaj gövdesi talep edilmez.
    with gmail_baglan() as servis:
        servis.users().getProfile(userId="me", fields="messagesTotal").execute()
    print("Gmail bağlantısı başarılı.")


def main():
    try:
        baglanti_testi()
    except FileNotFoundError:
        print("config/credentials.json dosyasının konumunu kontrol edin.")
    except HttpError as hata:
        print(f"Gmail API hatası (HTTP {hata.resp.status}). API ve izinleri kontrol edin.")
    except ValueError:
        print("credentials.json dosyasının Desktop app için indirildiğini kontrol edin.")
    except PermissionError:
        print("Dosya erişimini ve salt okunur OAuth iznini kontrol edin.")
    except KeyboardInterrupt:
        print("Bağlantı iptal edildi.")
    except Exception as hata:
        # OAuth yanıtında gizli bilgiler olabileceği için ayrıntıları yazdırma.
        print(f"Bağlantı kurulamadı ({type(hata).__name__}). Test hesabını ve ağ bağlantısını kontrol edin.")
    else:
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
