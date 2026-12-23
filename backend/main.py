import subprocess
import sys
from pathlib import Path


def main():
    """PhisGuard AI uygulamasını başlatır."""

    # Projenin ana dizinini belirler.
    proje_dizini = Path(__file__).resolve().parent

    # Güncel Streamlit arayüzünün dosya yolu.
    arayuz = proje_dizini / "src" / "arayuz_v3.py"

    # Streamlit uygulamasını mevcut Python ortamında başlatır.
    subprocess.run(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(arayuz),
            "--server.address",
            "127.0.0.1"
        ],
        cwd=proje_dizini,
        check=True
    )


if __name__ == "__main__":
    main()