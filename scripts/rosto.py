"""Acha o rosto de quem fala, para centralizar a câmera dentro do cartão.

Uso: python3 rosto.py "<vídeo>" t1 t2 t3 ...   (tempos onde a pessoa aparece falando para a câmera)
Imprime a mediana "x y" na base 1920x1080. Coloque em "rosto" no projeto.json.
"""
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent


def main(video, ts):
    with tempfile.TemporaryDirectory() as d:
        imgs = []
        for t in ts:
            f = Path(d) / f"{t}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", video, "-map", "0:v:0", "-frames:v", "1", "-vf", "scale=1920:1080", str(f)], check=True)
            imgs.append(str(f))
        out = subprocess.run(["swift", str(HERE / "rosto.swift"), *imgs], capture_output=True, text=True).stdout.split("\n")
    pts = [tuple(map(float, l.split())) for l in out if l.strip()]
    if not pts:
        sys.exit("nenhum rosto encontrado nesses tempos")
    x, y = statistics.median(p[0] for p in pts), statistics.median(p[1] for p in pts)
    print(f"{len(pts)} rostos; mediana x={x:.0f} y={y:.0f} (variação x {min(p[0] for p in pts):.0f} a {max(p[0] for p in pts):.0f})")
    if max(p[0] for p in pts) - min(p[0] for p in pts) > 250:
        print("AVISO: o rosto muda muito de lugar. Use só tempos com a câmera em tela cheia (sem tela gravada nem câmera pequena no canto).")
    print(f'"rosto": [{x:.0f}, {y:.0f}]')


if __name__ == "__main__":
    main(sys.argv[1], [float(t) for t in sys.argv[2:]])
