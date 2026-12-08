"""Transcreve o vídeo de referência com o tempo de cada palavra (Whisper, roda no seu Mac, de graça).

Uso: python3 transcrever.py "<vídeo>" "<pasta de trabalho>" [idioma, padrão pt]
Grava palavras.txt ("tempo palavra", uma por linha) e roteiro.txt (blocos de ~8 s, para ler e planejar).
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

# já tem o modelo em outro lugar? Defina a variável WHISPER_MODELO com o caminho
MODELO = Path(os.environ.get("WHISPER_MODELO") or Path.home() / "whisper-models" / "ggml-large-v3-turbo.bin")

ATRASO = 0.2   # o dtw marca o meio da palavra; medido em 896 palavras, tirar 0,2 s cai no começo dela


def main(video, pasta, idioma="pt"):
    if not MODELO.exists():
        sys.exit(f"Falta o modelo em {MODELO}. Rode scripts/instalar.sh.")
    pasta = Path(pasta)
    with tempfile.TemporaryDirectory() as tmp:
        wav, out = Path(tmp) / "fala.wav", Path(tmp) / "fala"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vn", "-ar", "16000", "-ac", "1", str(wav)], check=True)
        # --dtw: alinhamento fino por palavra (o tempo padrão do Whisper gruda as primeiras palavras da frase)
        # -mc 0: sem contexto entre trechos, senão em vídeo longo o Whisper às vezes repete a mesma frase sem parar
        subprocess.run(["whisper-cli", "-m", str(MODELO), "-l", idioma, "-mc", "0", "-nfa", "--dtw", "large.v3.turbo", "-f", str(wav), "-ojf", "-of", str(out)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        dados = json.loads((Path(tmp) / "fala.json").read_bytes().decode("utf-8", "replace"))
    W = []
    for seg in dados["transcription"]:
        for tk in seg["tokens"]:
            if tk["text"].startswith("[_"):
                continue
            if tk["text"].startswith(" ") or not W:
                dtw = tk.get("t_dtw", -1)
                t = dtw / 100 - ATRASO if dtw >= 0 else tk["offsets"]["from"] / 1000
                W.append([max(t, W[-1][0] if W else 0), tk["text"].strip()])
            else:
                W[-1][1] += tk["text"]
    W = [w for w in W if w[1]]
    (pasta / "palavras.txt").write_text("\n".join(f"{t:.2f} {w}" for t, w in W) + "\n")
    blocos, atual = [], []
    for t, w in W:
        if atual and t - atual[0][0] > 8:
            blocos.append(atual)
            atual = []
        atual.append((t, w))
    if atual:
        blocos.append(atual)
    (pasta / "roteiro.txt").write_text("\n".join(f"[{b[0][0]:.1f}] " + " ".join(w for _, w in b) for b in blocos) + "\n")
    print(f"{len(W)} palavras em {pasta / 'palavras.txt'}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
