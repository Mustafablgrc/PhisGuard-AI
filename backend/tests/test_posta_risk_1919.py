import pytest
from src import posta_risk

@pytest.mark.parametrize('skor,spf,dkim,dmarc,url,beklenen', [
    (-0.3,'pass','pass','pass','https://discord.gg/example','Düşük'),
    (0.3,'pass','pass','pass','https://discord.gg/example','Orta'),
    (-0.3,'none','pass','pass','https://discord.gg/example','Orta'),
    (-0.3,'pass','fail','pass','https://discord.gg/example','Orta'),
    (-0.3,'pass','pass','fail','https://discord.gg/example','Yüksek'),
    (-0.3,'pass','pass','pass','https://192.0.2.1/example','Yüksek'),
    (-0.3,'pass','pass','pass','https://user@example.org','Yüksek'),
])
def test_harici_hedef(monkeypatch, skor, spf, dkim, dmarc, url, beklenen):
    monkeypatch.setattr(posta_risk, 'kimlik', lambda p: dict(spf=spf, dkim=dkim, dmarc=dmarc))
    monkeypatch.setattr(posta_risk, 'baslik', lambda p, ad: 'test@ollama.com' if ad == 'From' else '')
    monkeypatch.setattr(posta_risk, 'tum_metinler', lambda p: [url])
    seviye, _, _, _, notlar = posta_risk.incele({}, skor)
    assert seviye == beklenen
    assert any('kayıt edilebilir alan' in n for n in notlar)

def test_alan_adi():
    assert posta_risk.ayni_alan('tm.openai.com', 'url3243.email.openai.com')
    assert posta_risk.ayni_alan('info.network.com.tr', 'ct.network.com.tr')
    assert not posta_risk.ayni_alan('openai.com', 'openai.com.example.net')
    assert not posta_risk.ayni_alan('a.github.io', 'b.github.io')
