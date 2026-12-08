"""Transforma as peças em vídeo com transparência.

  python3 renderizar.py checar            procura erro de código e texto vazando, sem renderizar (rápido, faça sempre antes)
  python3 renderizar.py previa 01         MP4 com o seu vídeo por baixo (antes: python3 gerar.py --previa 01)
  python3 renderizar.py rascunho 01 02    1080p rápido, para o conferir.py
  python3 renderizar.py final             todas, no tamanho da timeline (ProRes 4444 com transparência)
  python3 renderizar.py final 02          só a 02, depois de um ajuste
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from comum import AQUI, HF, Timeline, erro, projeto


def checar(pasta):
    """Erros que o HyperFrames acha na peça (código quebrado, arquivo faltando, texto vazando do cartão)."""
    r = subprocess.run(["npx", "--yes", HF, "check", pasta, "--json"], capture_output=True, text=True)
    try:
        dados = json.loads(r.stdout[r.stdout.index("{"):])
    except ValueError:
        return [(r.stdout + r.stderr)[-800:] or "o HyperFrames não respondeu"]
    achados = []

    def anda(o):
        if isinstance(o, dict):
            cod, msg = str(o.get("code")), str(o.get("message"))[:400]
            if o.get("severity") == "error" or (o.get("severity") == "warning" and "overflow" in cod):
                achados.append(f"{msg} {o.get('selector') or ''}".strip())
            elif cod == "line_unread":
                print("   aviso de leitura:", msg[:150])
            o = list(o.values())
        if isinstance(o, list):
            for x in o:
                anda(x)

    anda(dados)
    return list(dict.fromkeys(achados)) or ([] if dados.get("ok") else ["a checagem falhou sem dizer por quê"])


def main(modo, ids):
    if modo not in ("checar", "previa", "rascunho", "final"):
        erro("use checar, previa, rascunho ou final")
    tl = Timeline(projeto()["xml"])
    ids = ids or sorted(p.stem for p in (AQUI / "pecas").glob("*.html") if not p.stem.endswith("_previa"))
    (AQUI / "renders").mkdir(exist_ok=True)
    falhas = 0
    for i in ids:
        html = AQUI / "pecas" / (f"{i}_previa.html" if modo == "previa" else f"{i}.html")
        if not html.exists():
            erro(f"não achei {html.name}. Rode antes: python3 gerar.py" + (f" --previa {i}" if modo == "previa" else ""))
        out = AQUI / "renders" / f"{modo}_{i}.{'mp4' if modo == 'previa' else 'mov'}"
        out.unlink(missing_ok=True)
        extra = {"checar": [], "previa": [], "rascunho": ["--format", "mov", "-q", "draft"],
                 "final": ["--format", "mov", "--resolution", "landscape-4k" if tl.largura > 1920 else "landscape"]}[modo]
        t0 = time.time()
        with tempfile.TemporaryDirectory() as tmp:           # um projeto isolado por peça
            shutil.copy(html, Path(tmp) / "index.html")
            os.symlink(AQUI / "assets", Path(tmp) / "assets")
            if modo in ("checar", "final"):
                ruins = checar(tmp)
                falhas += bool(ruins)
                print(f"{i} " + ("\n   ".join(["ERRO"] + ruins) if ruins else "sem erros"), flush=True)
                if ruins or modo == "checar":
                    continue
            r = subprocess.run(["npx", "--yes", HF, "render", tmp, "-f", tl.fps(), "-o", str(out), *extra], capture_output=True, text=True)
        if r.returncode or not out.exists():
            falhas += 1
            print(f"{i} FALHOU\n" + (r.stdout + r.stderr)[-1500:])
        else:
            print(f"{i} ok  {time.time() - t0:.0f} s  {out.stat().st_size / 1e6:.0f} MB  {out.relative_to(AQUI)}", flush=True)
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        erro(__doc__)
    main(sys.argv[1], sys.argv[2:])
