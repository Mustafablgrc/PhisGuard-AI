"""PhisGuard AI • Yerel SMS analizi. Proje kökünden çalıştırın.
python -m uvicorn src.mobil_api_panel:app --host 127.0.0.1 --port 8000 --no-access-log
"""

from contextlib import asynccontextmanager
from math import isfinite
from collections import deque
from threading import Lock
from uuid import uuid4
from datetime import datetime
from itertools import count
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from src.egitim import modeli_yukle
from src.tahmin import mesaj_analiz_et


@asynccontextmanager
async def omur(app: FastAPI):
    app.state.kilit = Lock()
    app.state.oturum = uuid4().hex
    app.state.kayitlar = deque(maxlen=100)
    app.state.sira = count(1)
    app.state.model = modeli_yukle()
    if app.state.model is None:
        raise RuntimeError("PhisGuard modeli yüklenemedi.")
    yield
    del app.state.model


app = FastAPI(title="PhisGuard AI Mobil", lifespan=omur)


class Sms(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    mesaj: str = Field(min_length=1, max_length=4096, strict=True)


@app.exception_handler(RequestValidationError)
async def gecersiz_istek(request, exc):
    # Hatalı girişlerde de SMS içeriğini yanıta ekleme.
    return JSONResponse(
        status_code=422,
        content={"hata": "Yalnızca mesaj alanını gönderin (1–4096 karakter)."},
    )


@app.get("/durum")
def durum():
    return {"durum": "hazir"}


@app.post("/analiz")
def analiz(sms: Sms, request: Request):
    try:
        sonuc = mesaj_analiz_et(request.app.state.model, sms.mesaj)
        tahmin = int(sonuc["tahmin"])
        skor = float(sonuc["karar_skoru"])
        if tahmin not in (0, 1) or not isfinite(skor):
            raise ValueError
    except Exception:
        return JSONResponse(status_code=500, content={"hata": "Analiz tamamlanamadı."})
    state = request.app.state
    with state.kilit:
        state.kayitlar.append(
            dict(
                no=next(state.sira),
                saat=datetime.now().strftime("%H:%M:%S"),
                tahmin=tahmin,
                karar_skoru=skor,
            )
        )
    return {
        "tahmin": tahmin,
        "etiket": "Şüpheli" if tahmin else "Normal",
        "karar_skoru": skor,
    }


@app.get("/ozet")
def ozet(request: Request):
    state = request.app.state
    with state.kilit:
        veri = dict(oturum=state.oturum, kayitlar=list(state.kayitlar))
    return JSONResponse(veri, headers={"Cache-Control": "no-store"})
