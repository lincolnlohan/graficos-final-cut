"""Cria um vídeo de mentira (voz do Mac e um boneco) e o XML dele, para testar tudo sem usar vídeo seu.

Uso: python3 exemplo/criar_exemplo.py <pasta nova>
"""
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FPS, FIM, CORTES = 30, 40, [0, 5, 21, 40]
FALAS = [(0.6, "Olá! Este é um vídeo de exemplo."),
         (5.4, "Antes de gravar, eu faço três coisas. Escrevo o roteiro, testo o microfone, e limpo a lente."),
         (13.2, "Depois, eu peço para o Claude: faz um resumo deste roteiro."),
         (21.3, "São três passos. Você corta o vídeo. Exporta o XML. E pede os gráficos."),
         (28.7, "O Claude faz os gráficos e a animação. O corte e a decisão são seus."),
         (36.5, "Pronto! Agora é a sua vez.")]


def roda(*a):
    subprocess.run(list(map(str, a)), check=True)


def main(pasta):
    pasta = Path(pasta).expanduser().resolve()
    if pasta.exists():
        sys.exit(f"ERRO: {pasta} já existe")
    pasta.mkdir(parents=True)
    video = pasta / "exemplo.mp4"
    vozes = subprocess.run(["say", "-v", "?"], capture_output=True, text=True).stdout
    voz = ["-v", "Luciana"] if "Luciana" in vozes else []
    with tempfile.TemporaryDirectory() as tmp:
        ent, filtros = [], []
        for i, (t, fala) in enumerate(FALAS):
            f = Path(tmp) / f"{i}.aiff"
            roda("say", *voz, "-o", f, fala)
            ent += ["-i", f]
            filtros.append(f"[{i + 1}:a]aresample=48000,adelay={int(t * 1000)}:all=1[a{i}]")
        # o boneco: cabeça (elipse) e ombros (elipse maior) sobre um degradê
        cabeca, ombros = "lt(pow((X-480)/62,2)+pow((Y-200)/80,2),1)", "lt(pow((X-480)/190,2)+pow((Y-520)/220,2),1)"
        lum = f"if({cabeca},196,if({ombros},92,150-Y*0.10+20*sin(X/150)))"
        roda("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=gray:s=960x540:r=1:d=1,format=yuv444p,geq=lum='{lum}':cb=128:cr=128,scale=2000:1125,loop=-1:1:0,fps={FPS},crop=1920:1080:x='40+14*sin(t*0.9)':y='22+8*sin(t*1.7)'",
             *ent, "-filter_complex", ";".join(filtros) + ";" + "".join(f"[a{i}]" for i in range(len(FALAS))) + f"amix=inputs={len(FALAS)}:normalize=0,apad[a]",
             "-map", "0:v", "-map", "[a]", "-t", FIM, "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2", video)
    clipes = "\n".join(f'            <asset-clip ref="r2" offset="{a}s" name="exemplo" start="{a}s" duration="{b - a}s" format="r1" audioRole="dialogue"/>' for a, b in zip(CORTES, CORTES[1:]))
    xml = pasta / "exemplo.fcpxml"
    xml.write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>
<fcpxml version="1.10">
  <resources>
    <format id="r1" name="FFVideoFormat1080p{FPS}" frameDuration="100/{FPS * 100}s" width="1920" height="1080" colorSpace="1-1-1 (Rec. 709)"/>
    <asset id="r2" name="exemplo" start="0s" duration="{FIM}s" hasVideo="1" format="r1" videoSources="1" hasAudio="1" audioSources="1" audioChannels="2" audioRate="48000">
      <media-rep kind="original-media" src="file://{urllib.parse.quote(str(video))}"/>
    </asset>
  </resources>
  <library>
    <event name="Exemplo gráficos">
      <project name="Exemplo">
        <sequence format="r1" duration="{FIM}s" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k">
          <spine>
{clipes}
          </spine>
        </sequence>
      </project>
    </event>
  </library>
</fcpxml>
""")
    roda(sys.executable, AQUI.parent / "scripts" / "novo_projeto.py", pasta, xml, video)
    work = pasta / "Graficos Claude" / "trabalho"
    shutil.copy(AQUI / "cenas.js", work / "cenas.js")
    cfg = json.loads((work / "projeto.json").read_text())
    cfg.update(json.loads((AQUI / "pecas.json").read_text()))
    (work / "projeto.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
    print("agora, dentro da pasta de trabalho: python3 gerar.py && python3 renderizar.py final && python3 entregar.py")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
