"""Cria a pasta de trabalho de um vídeo, dentro da pasta do projeto dele.

Uso: python3 novo_projeto.py "<pasta do vídeo>" "<XML do corte (.fcpxml ou .fcpxmld)>" "<vídeo de referência do mesmo corte>"
Cria <pasta do vídeo>/Graficos Claude/ (entrega) e, dentro dela, trabalho/ (código das peças).
"""
import json
import shutil
import sys
from pathlib import Path

MODELO = Path(__file__).resolve().parent.parent / "modelo"
MEU_TEMA = Path.home() / ".graficos-final-cut" / "tema.css"


def main(pasta, xml, ref):
    pasta, xml, ref = (Path(p).expanduser().resolve() for p in (pasta, xml, ref))
    for p in (pasta, xml, ref):
        if not p.exists():
            sys.exit(f"ERRO: não achei {p}")
    saida = pasta / "Graficos Claude"
    work = saida / "trabalho"
    if work.exists():
        sys.exit(f"ERRO: {work} já existe. Continue nela ou apague antes de começar de novo.")
    shutil.copytree(MODELO, work, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
    if MEU_TEMA.exists():
        shutil.copy(MEU_TEMA, work / "tema.css")
        print("usando o seu tema:", MEU_TEMA)
    (work / "projeto.json").write_text(json.dumps({
        "xml": str(xml), "video_ref": str(ref), "saida": str(saida),
        "rosto": [960, 400], "sons_db": 0, "pecas": [],
    }, indent=2, ensure_ascii=False) + "\n")
    print("pasta de trabalho:", work)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
