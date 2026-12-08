"""Gera uma animação por peça (pecas/NN.html) a partir de projeto.json + cenas.js + tema.css, conferindo tudo antes do render.

  python3 gerar.py              gera todas as peças (fundo transparente, para o Final Cut)
  python3 gerar.py --previa 01  gera também pecas/01_previa.html, com o seu vídeo por baixo, para assistir antes de aprovar
"""
import json
import re
import subprocess
import sys

from comum import AQUI, Camera, Timeline, erro, pecas, projeto

PAGINA = """<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>%(css)s</style></head><body>
<!-- %(nome)s. Gerado pelo gerar.py: edite cenas.js, não este arquivo. -->
<div id="root" data-composition-id="main" data-start="0" data-duration="%(dur)s" data-width="1920" data-height="1080">
%(video)s<div id="fundo-caixa"><div id="fundo"></div><div id="pontos"></div></div><div id="cam-sombra"></div><div id="cam-borda"></div><div id="palco"></div></div>
<script>
const SCENE = %(cena)s, ICONES = %(icones)s;
%(motor)s
%(cenas)s
if (!CENAS[SCENE.id]) throw new Error("Falta CENAS[" + SCENE.id + "] em cenas.js");
CENAS[SCENE.id]();
%(camera)s
tl.to({}, { duration: .01 }, %(ultimo)s);
window.__timelines = window.__timelines || {}; window.__timelines["main"] = tl;
</script></body></html>
"""


def previa(p, tl, cam, ref):
    """O trecho do vídeo de referência por baixo, com a câmera animada igual vai ficar no Final Cut."""
    pasta = AQUI / "assets" / "previa"
    pasta.mkdir(parents=True, exist_ok=True)
    mp4, wav = pasta / f"{p['id']}.mp4", pasta / f"{p['id']}.wav"
    ini, dur = f"{tl.seg(p['a']):.4f}", f"{tl.seg(p['b'] - p['a']):.4f}"
    base = ["ffmpeg", "-v", "error", "-y", "-ss", ini, "-t", dur, "-i", ref]
    subprocess.run(base + ["-map", "0:v:0", "-vf", "scale=1920:1080", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-g", "12", str(mp4)], check=True)
    subprocess.run(base + ["-map", "0:a:0", "-ar", "48000", "-ac", "2", str(wav)], check=True)
    html = (f'<video id="cam" class="clip" src="assets/previa/{mp4.name}" muted playsinline data-start="0" data-duration="{dur}" data-track-index="0" '
            f'style="position:absolute;left:0;top:0;width:1920px;height:1080px"></video>'
            f'<audio id="voz" class="clip" src="assets/previa/{wav.name}" data-start="0" data-duration="{dur}" data-track-index="19" data-volume="1"></audio>\n')
    js, ant = [], None
    for k in range(p["a"], p["b"]):
        pos = cam.em(k)
        if pos != ant:
            js.append('tl.set("#cam", {x: %.3f, y: %.3f, scale: %.5f}, %.5f);' % (*pos, tl.seg(k - p["a"])))
        ant = pos
    return html, "\n".join(js)


def main():
    cfg = projeto()
    tl = Timeline(cfg["xml"])
    lista = pecas(cfg, tl)
    if not lista:
        erro("o projeto.json ainda não tem peças")
    cam = Camera(cfg, lista)
    ler = lambda n: (AQUI / n).read_text()
    css, motor, cenas, icones = ler("tema.css") + ler("estilo.css"), ler("motor.js"), ler("cenas.js"), json.loads(ler("icones.json"))
    com_previa = sys.argv[sys.argv.index("--previa") + 1:] if "--previa" in sys.argv else []
    for i in com_previa:
        if i not in [p["id"] for p in lista]:
            erro(f"não existe a peça {i}")
    (AQUI / "pecas").mkdir(exist_ok=True)
    for velho in (AQUI / "pecas").glob("*.html"):
        velho.unlink()
    total = 0
    for p in lista:
        if not re.search(rf"CENAS\[[\"']{re.escape(p['id'])}[\"']\]", cenas):
            erro(f"falta CENAS[\"{p['id']}\"] em cenas.js")
        a, b = tl.seg(p["a"]), tl.seg(p["b"])
        dur = round(b - a, 5)
        total += dur
        cena = dict(id=p["id"], start=round(a, 5), end=round(b, 5), moves=[[round(tl.seg(k), 5), round(tl.seg(q), 5), de, para] for k, q, de, para in p["mv"]])
        base = dict(css=css, nome=p["nome"], dur=dur, video="", cena=json.dumps(cena), icones=json.dumps(icones), motor=motor, cenas=cenas, camera="", ultimo=round(dur - .05, 3))
        (AQUI / "pecas" / f"{p['id']}.html").write_text(PAGINA % base)
        if p["id"] in com_previa:
            base["video"], base["camera"] = previa(p, tl, cam, cfg["video_ref"])
            (AQUI / "pecas" / f"{p['id']}_previa.html").write_text(PAGINA % base)
        print(f"{p['id']}  {a:8.2f} a {b:8.2f} s  ({dur:5.1f} s)  {p['nome']}")
        for nome in tl.por_cima(p["a"], p["b"]):
            print(f"    AVISO: \"{nome}\" está por cima da câmera nesse trecho. O gráfico vai cobrir.")
    print(f"{len(lista)} peças, {total:.1f} s. Timeline {tl.largura}x{tl.altura} a {float(1 / tl.fd):.2f} quadros/s.")


if __name__ == "__main__":
    main()
