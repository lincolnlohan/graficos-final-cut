"""Monta a entrega para o Final Cut. O seu projeto original não é alterado: sai um XML novo, com um projeto novo.

  python3 entregar.py            copia as peças e grava o XML
  python3 entregar.py --so-xml   só refaz o XML

No XML: os gráficos na faixa de cima, os sons na faixa de baixo e a câmera animada com keyframes de Transformar
no seu próprio clipe. É 1 keyframe por quadro, para a câmera andar exatamente junto com a janela do gráfico.
"""
import subprocess
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from pathlib import Path

from comum import AQUI, VIDEO, Camera, Timeline, erro, pecas, projeto, tempo

# o FCPXML exige ordem: o que vem ANTES de cada coisa que a gente insere
ANTES_TRANSFORM = {"param", "note", "conform-rate", "timeMap", "audio-role-source", "object-tracker", "adjust-crop", "adjust-corners", "adjust-conform"}
ANTES_CONECTADO = {"param", "note", "conform-rate", "timeMap", "object-tracker", "mc-source"}


def fr(x):
    x = F(x)
    return f"{x.numerator}s" if x.denominator == 1 else f"{x.numerator}/{x.denominator}s"


def por(pai, filho, antes, adjust=False):
    pos = 0
    for i, c in enumerate(pai):
        if c.tag in antes or (adjust and c.tag.startswith("adjust-")):
            pos = i + 1
    pai.insert(pos, filho)


def ffprobe(p, campo, faixa):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", faixa, "-show_entries", f"stream={campo}", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return r.stdout.strip().strip(",")


def transformar(c, ini, fim, tl, cam, marcados):
    """Anima a câmera no clipe c. Se você já tinha um zoom fixo nele, os dois se somam."""
    if all(cam.valor(k) == 0 for k in range(ini, fim)):
        return
    onde = f"clipe em {tl.seg(ini):.2f} s"
    if c.tag not in VIDEO:
        print(f"AVISO: {onde} é '{c.tag}' e não tem câmera para mover")
        return
    alvo = c
    if c.tag == "mc-clip":                                   # no multicam o Transformar fica no ângulo, não no clipe
        alvo = next((s for s in c.findall("mc-source") if s.get("srcEnable", "all") in ("all", "video")), None)
        if alvo is None:
            erro(f"{onde}: multicam sem ângulo de vídeo no XML")
    velho = alvo.find("adjust-transform")
    px, py, sx, sy, attrs = 0.0, 0.0, 1.0, 1.0, {}
    if velho is not None and velho.get("enabled", "1") == "1":
        if velho.find("param") is not None:
            erro(f"{onde} já tem Transformar com keyframes. Tire os keyframes desse clipe ou mude o gráfico de lugar.")
        attrs = dict(velho.attrib)
        px, py = map(float, attrs.pop("position", "0 0").split())
        sx, sy = map(float, attrs.pop("scale", "1 1").split())
    if velho is not None:
        alvo.remove(velho)

    def vals(k):                                             # o Final Cut mede posição em % da altura, com y para cima
        x, y, s = cam.em(k)
        return f"{x / 10.8 + s * px:.4f} {-y / 10.8 + s * py:.4f}", f"{s * sx:.5f} {s * sy:.5f}"

    tr = ET.Element("adjust-transform", attrs)
    if len({cam.valor(k) for k in range(ini, fim)}) == 1:
        p, s = vals(ini)
        tr.set("position", p)
        tr.set("scale", s)
        info = "cartão fixo"
    else:
        ks = [k for k in range(ini, fim) if k in marcados]
        for j, nome in enumerate(("position", "scale")):
            ka = ET.SubElement(ET.SubElement(tr, "param", name=nome), "keyframeAnimation")
            for k in ks:
                ET.SubElement(ka, "keyframe", time=fr(tempo(c.get("start")) + (k - ini) * tl.fd), value=vals(k)[j], interp="linear", curve="linear")
        info = f"{len(ks)} keyframes"
    por(alvo, tr, ANTES_TRANSFORM)
    print(f"câmera: {onde}: {info}")


def main(so_xml):
    cfg = projeto()
    tl = Timeline(cfg["xml"])
    lista = pecas(cfg, tl)
    cam = Camera(cfg, lista)
    saida = Path(cfg["saida"])
    (saida / "Sons").mkdir(parents=True, exist_ok=True)
    res = tl.raiz.find("resources")
    prox = max((int(e.get("id")[1:]) for e in res if e.get("id", "")[1:].isdigit()), default=0) + 1
    lanes = [int(e.get("lane")) for e in tl.seq.iter() if e.get("lane")]
    cima, baixo = max(lanes + [0]) + 1, min(lanes + [0]) - 1

    def recurso(tag, **a):
        nonlocal prox
        rid, prox = f"r{prox}", prox + 1
        e = ET.Element(tag, id=rid, **a)
        res.insert(sum(1 for x in res if x.tag == "format"), e) if tag == "format" else res.append(e)
        return rid, e

    w, h = (3840, 2160) if tl.largura > 1920 else (1920, 1080)
    fmt, _ = recurso("format", frameDuration=fr(tl.fd), width=str(w), height=str(h), colorSpace="1-1-1 (Rec. 709)")

    def asset(arq, dur, **a):
        rid, e = recurso("asset", name=arq.stem, start="0s", duration=dur, **a)
        ET.SubElement(e, "media-rep", kind="original-media", src="file://" + urllib.parse.quote(str(arq)))
        return rid

    for p in lista:
        src = AQUI / "renders" / f"final_{p['id']}.mov"
        nome = f"{p['id']} {p['nome']}".replace("/", "-").replace(":", "-")
        mov, wav = saida / f"{nome}.mov", saida / "Sons" / f"{nome} - som.wav"
        if not so_xml:
            if not src.exists():
                erro(f"falta renderizar a peça {p['id']}: python3 renderizar.py final {p['id']}")
            quadros = int(ffprobe(src, "nb_frames", "v:0"))
            if quadros < p["b"] - p["a"]:
                erro(f"a peça {p['id']} tem {quadros} quadros e precisa de {p['b'] - p['a']}. Renderize de novo.")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map", "0:v:0", "-c", "copy", str(mov)], check=True)
            wav.unlink(missing_ok=True)
            if ffprobe(src, "index", "a:0"):
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map", "0:a:0", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(wav)], check=True)
        if not mov.exists():
            erro(f"não achei {mov}")
        pai, ini, _ = tl.clipe_em(p["a"])
        base = tempo(pai.get("start")) if pai.get("start") else F(0)
        local, dur = fr(base + (p["a"] - ini) * tl.fd), fr((p["b"] - p["a"]) * tl.fd)
        if wav.exists():
            s = ET.Element("asset-clip", ref=asset(wav, dur, hasAudio="1", audioSources="1", audioChannels="2", audioRate="48000"), lane=str(baixo), offset=local, name=wav.stem, duration=dur, audioRole="effects")
            ET.SubElement(s, "adjust-volume", amount=f"{cfg.get('sons_db', 0)}dB")
            por(pai, s, ANTES_CONECTADO, adjust=True)
        por(pai, ET.Element("asset-clip", ref=asset(mov, dur, hasVideo="1", format=fmt, videoSources="1"), lane=str(cima), offset=local, name=mov.stem, duration=dur, format=fmt), ANTES_CONECTADO, adjust=True)

    marcados = cam.marcados()
    for c, a, b in tl.clipes:
        transformar(c, a, b, tl, cam, marcados)

    nome = f"{tl.projeto.get('name')} - com gráficos"
    tl.projeto.set("name", nome)
    tl.projeto.attrib.pop("uid", None)                       # sem isso o Final Cut pode achar que é o projeto antigo
    out = saida / (nome.replace("/", "-").replace(":", "-") + ".fcpxml")
    out.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n\n' + ET.tostring(tl.raiz, encoding="unicode"))
    print("pronto:", out)


if __name__ == "__main__":
    main("--so-xml" in sys.argv)
