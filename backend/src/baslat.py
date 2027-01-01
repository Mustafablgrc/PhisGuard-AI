"""Mobil API ve web arayüzünün birlikte çalışmasını yönetir."""

import json
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

KOK = Path(__file__).resolve().parents[1]
ADRES = "127.0.0.1"
PORT = 8000


def _calistir(modul, *argumanlar):
    # Her iki servis de ana programın Python ortamını kullanır.
    return subprocess.Popen([sys.executable, "-m", modul, *argumanlar], cwd=KOK)


def _api_bekle(api):
    """Model yüklenip API hazır olana kadar en fazla 60 saniye bekler."""
    son = time.monotonic() + 60
    while time.monotonic() < son:
        if api.poll() is not None:
            raise RuntimeError("Mobil API başlatılamadı. Yukarıdaki hatayı kontrol edin.")
        try:
            with urlopen(f"http://{ADRES}:{PORT}/durum", timeout=1) as yanit:
                if json.load(yanit) == {"durum": "hazir"}:
                    return
        except (OSError, ValueError):
            pass
        time.sleep(0.25)
    raise RuntimeError("Mobil API 60 saniye içinde hazır olmadı.")


def _durdur(surec):
    # Sadece bu programın başlattığı süreçleri kapatır.
    if surec is not None and surec.poll() is None:
        surec.terminate()
        try:
            surec.wait(timeout=5)
        except subprocess.TimeoutExpired:
            surec.kill()
            surec.wait()


def baslat():
    """Önce API'yi, ardından Streamlit arayüzünü açar."""
    api = arayuz = None
    try:
        # Açık bir sunucu varsa yanlış oturuma bağlanmayı önler.
        with socket.socket() as kontrol:
            kontrol.settimeout(0.5)
            if kontrol.connect_ex((ADRES, PORT)) == 0:
                raise RuntimeError("8000 portu kullanımda. Açık API varsa kapatın.")

        api = _calistir("uvicorn", "src.mobil_api_panel:app", "--host", ADRES,
                        "--port", str(PORT), "--no-access-log")
        _api_bekle(api)
        arayuz = _calistir("streamlit", "run", str(KOK / "src" / "arayuz_mobil.py"),
                           "--server.address", ADRES)
        print("Servisleri kapatmak için bu terminalde Ctrl+C tuşlarına basın.")
        while arayuz.poll() is None:
            if api.poll() is not None:
                raise RuntimeError("Mobil API beklenmedik şekilde kapandı.")
            time.sleep(0.5)
        if arayuz.returncode:
            raise RuntimeError("Streamlit hata ile kapandı.")
    except KeyboardInterrupt:
        print("PhisGuard AI kapatılıyor...")
    except (OSError, RuntimeError) as hata:
        raise SystemExit(f"PhisGuard AI: {hata}") from hata
    finally:
        _durdur(arayuz)
        _durdur(api)
