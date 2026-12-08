"""Mostra como a peça vai ficar no Final Cut: quadros do seu vídeo, com a câmera na posição do XML e o gráfico por cima.

  python3 conferir.py 01 12.5 15 18.2     tempos da timeline, em segundos  ->  renders/conferir_01.jpg
Usa o render final da peça; se não tiver, o rascunho.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from comum import AQUI, Camera, Timeline, erro, pecas, projeto


def main(i, tempos):
    cfg = projeto()
    tl = Timeline(cfg["xml"])
    lista = pecas(cfg, tl)
    cam = Camera(cfg, lista)
    p = next((p for p in lista if p["id"] == i), None) or erro(f"não existe a peça {i}")
    mov = next((m for m in (AQUI / "renders" / f"{x}_{i}.mov" for x in ("final", "rascunho")) if m.exists()), None) or erro(f"a peça {i} ainda não foi renderizada")
    saida = AQUI / "renders" / f"conferir_{i}.jpg"
    with tempfile.TemporaryDirectory() as tmp:
        for n, t in enumerate(tempos):
            k = tl.quadro(t)
            if not p["a"] <= k < p["b"]:
                erro(f"{t} s está fora da peça {i} ({tl.seg(p['a']):.2f} a {tl.seg(p['b']):.2f})")
            x, y, s = cam.em(k)
            w, h = round(1920 * s / 2) * 2, round(1080 * s / 2) * 2
            meio = tl.seg(1) / 2
            fc = (f"color=black:s=1920x1080[p];[0:v:0]scale={w}:{h},setpts=0[c];[p][c]overlay={round(960 - w / 2 + x)}:{round(540 - h / 2 + y)}[b];"
                  f"[1:v:0]scale=1920:1080,format=rgba,setpts=0[g];[b][g]overlay,scale=960:540")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(tl.seg(k) - meio, 0):.5f}", "-i", cfg["video_ref"], "-ss", f"{max(tl.seg(k - p['a']) - meio, 0):.5f}", "-i", str(mov),
                            "-filter_complex", fc, "-frames:v", "1", str(Path(tmp) / f"{n:03d}.png")], check=True)
        col = min(3, len(tempos))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", f"{tmp}/%03d.png", "-vf", f"tile={col}x{-(-len(tempos) // col)}:padding=6", "-frames:v", "1", "-q:v", "3", "-update", "1", str(saida)], check=True)
    print(saida)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        erro(__doc__)
    main(sys.argv[1], [float(t) for t in sys.argv[2:]])
