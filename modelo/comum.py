"""O que gerar.py, renderizar.py, conferir.py e entregar.py têm em comum: ler o projeto, o XML do Final Cut e calcular a câmera.

Estados da câmera: N = tela cheia | C = cartão à esquerda | X = fundo fechado (a câmera está escondida atrás dos passos).
Por dentro, tudo é contado em QUADROS inteiros da timeline. Segundos só aparecem no projeto.json e nas animações.
"""
import json
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from pathlib import Path

AQUI = Path(__file__).resolve().parent
HF = "hyperframes@0.8.214"
CARTAO = (64, 64, 820, 952)   # x, y, largura, altura em 1920x1080: igual ao buraco C do motor.js
ESCALA = 0.94                 # tamanho da câmera dentro do cartão
VIDEO = {"asset-clip", "clip", "sync-clip", "mc-clip", "ref-clip", "video"}


def erro(msg):
    sys.exit(f"ERRO: {msg}")


def tempo(s):
    return F(s.rstrip("s")) if s else F(0)


def projeto():
    return json.loads((AQUI / "projeto.json").read_text())


class Timeline:
    """A timeline do XML exportado: quadro, tamanho e clipes da linha principal."""

    def __init__(self, caminho):
        p = Path(caminho)
        p = p / "Info.fcpxml" if p.suffix == ".fcpxmld" else p
        if not p.exists():
            erro(f"não achei o XML: {p}")
        self.raiz = ET.parse(p).getroot()
        projetos = self.raiz.findall(".//project")
        if len(projetos) != 1:
            erro(f"o XML tem {len(projetos)} projetos. No Final Cut, selecione só o projeto do vídeo e exporte de novo.")
        self.projeto, self.seq = projetos[0], projetos[0].find("sequence")
        fmt = next(f for f in self.raiz.iter("format") if f.get("id") == self.seq.get("format"))
        self.fd = tempo(fmt.get("frameDuration"))            # duração de 1 quadro, exata (29,97 = 1001/30000)
        self.largura, self.altura = int(fmt.get("width")), int(fmt.get("height"))
        if abs(self.largura / self.altura - 16 / 9) > 0.01:
            erro(f"a timeline é {self.largura}x{self.altura}. Por enquanto só funciona em 16:9 (1920x1080 ou 3840x2160).")
        self.clipes, pos, zero = [], None, None              # (elemento, primeiro quadro, quadro depois do último)
        for c in self.seq.find("spine"):
            if c.tag == "transition":
                continue
            off = tempo(c.get("offset")) if c.get("offset") else (pos or F(0))
            dur = tempo(c.get("duration"))
            if not dur and c.get("ref"):                     # asset-clip pode omitir a duração
                dur = next(tempo(a.get("duration")) for a in self.raiz.iter("asset") if a.get("id") == c.get("ref"))
            zero = off if zero is None else zero             # timecode inicial da timeline
            pos = off + dur
            self.clipes.append((c, round((off - zero) / self.fd), round((pos - zero) / self.fd)))

    def quadro(self, t):
        return round(F(str(t)) / self.fd)

    def seg(self, k):
        return float(k * self.fd)

    def fps(self):
        r = 1 / self.fd
        return str(r.numerator) if r.denominator == 1 else f"{r.numerator}/{r.denominator}"

    def clipe_em(self, k):
        for c, a, b in self.clipes:
            if a <= k < b:
                return c, a, b
        erro(f"não tem clipe na timeline em {self.seg(k):.2f} s")

    def cortes(self):
        return {a for _, a, _ in self.clipes} | {b for _, _, b in self.clipes}

    def por_cima(self, a, b):
        """Vídeos conectados acima da câmera entre os quadros a e b (B-roll, tela gravada, títulos)."""
        achados = []
        for c, ini, _ in self.clipes:
            for f in c:
                if int(f.get("lane") or 0) < 1 or f.tag not in VIDEO | {"title", "spine"}:
                    continue
                dur = tempo(f.get("duration")) or sum((tempo(x.get("duration")) for x in f if x.tag != "transition"), F(0))
                k0 = ini + round((tempo(f.get("offset")) - tempo(c.get("start"))) / self.fd)
                if k0 < b and k0 + round(dur / self.fd) > a:
                    achados.append(f.get("name") or f.tag)
        return achados


def pecas(cfg, tl):
    """Peças do projeto.json com os tempos já encaixados em quadros, conferidas. Movimento: (quadro, quadros, de, para)."""
    cortes, saida, fim_ant = tl.cortes(), [], None
    for p in sorted(cfg["pecas"], key=lambda p: p["inicio"]):
        i, a, b = p["id"], tl.quadro(p["inicio"]), tl.quadro(p["fim"])
        if b <= a:
            erro(f"peça {i}: o fim vem antes do início")
        if fim_ant and a < fim_ant[1]:
            erro(f"peça {i} começa antes de a peça {fim_ant[0]} terminar")
        mv, ant = [], None
        for t, d, de, para in p.get("camera", []):
            k, q = tl.quadro(t), tl.quadro(d)
            if {de, para} - set("NCX") or de == para:
                erro(f"peça {i}: movimento {de} para {para} não existe (use N, C e X)")
            if ant and (de != ant[3] or k < ant[0] + ant[1]):
                erro(f"peça {i}: o movimento em {t} s não continua o anterior")
            if k < a or k + q > b:
                erro(f"peça {i}: o movimento em {t} s sai da peça")
            if q and "X" not in (de, para) and not any(c0 <= k and k + q <= c1 for _, c0, c1 in tl.clipes):
                erro(f"peça {i}: o movimento de {t} a {t + d:.2f} s atravessa um corte. Mude o tempo para dentro de um clipe só.")
            ant = (k, q, de, para)
            mv.append(ant)
        if mv and mv[0][2] == "C" and a not in cortes:
            erro(f"peça {i} já começa com a câmera no cartão: o início precisa cair num corte")
        if mv and mv[-1][3] == "C" and b not in cortes:
            erro(f"peça {i} termina com a câmera no cartão: volte para N ou termine num corte")
        saida.append(dict(id=i, nome=p["nome"], a=a, b=b, mv=mv))
        fim_ant = (i, b)
    return saida


def curva(p):
    """power3.inOut do GSAP: a mesma curva do buraco no motor.js, senão aparece preto em volta da câmera."""
    p = min(max(p, 0.0), 1.0)
    return (2 * p) ** 4 / 2 if p < 0.5 else 1 - (2 * (1 - p)) ** 4 / 2


class Camera:
    """Posição da câmera em cada quadro: (x, y, escala), em pixels de 1920x1080, com y para baixo."""

    def __init__(self, cfg, lista):
        fx, fy = cfg.get("rosto") or (960, 400)
        x, y, w, h = CARTAO
        tx = x + w / 2 - ((fx - 960) * ESCALA + 960)         # rosto no meio do cartão...
        ty = y + h * 0.38 - ((fy - 540) * ESCALA + 540)      # ...e um pouco acima do centro
        tx = min(max(tx, x + w - 960 - 960 * ESCALA), x - 960 + 960 * ESCALA)   # sem deixar borda preta
        ty = min(max(ty, y + h - 540 - 540 * ESCALA), y - 540 + 540 * ESCALA)
        self.cartao = (tx, ty, ESCALA)
        self.ev = []                                         # (quadro, quadros, de, para): 0 = cheia, 1 = cartão
        for p in lista:
            v = 0
            if p["mv"] and p["mv"][0][2] == "C":
                self.ev.append((p["a"], 0, 0, 1)); v = 1
            for k, q, de, para in p["mv"]:
                if para == "X":
                    continue                                 # a câmera fica onde está, escondida
                alvo = int(para == "C")
                self.ev.append((k, 0 if de == "X" else q, v, alvo)); v = alvo
            if v or (p["mv"] and p["mv"][-1][3] == "X"):
                self.ev.append((p["b"], 0, v, 0))

    def valor(self, k):
        v = 0.0
        for k0, q, de, para in self.ev:
            if k < k0:
                break
            v = float(para) if k >= k0 + q else de + (para - de) * curva((k - k0) / q)
        return v

    def em(self, k):
        v = self.valor(k)
        return self.cartao[0] * v, self.cartao[1] * v, 1 + (self.cartao[2] - 1) * v

    def marcados(self):
        """Quadros que precisam de keyframe: 1 por quadro nos movimentos, 1 de cada lado dos saltos."""
        m = set()
        for k0, q, *_ in self.ev:
            m |= set(range(k0 - 1, k0 + q + 2)) if q else {k0 - 1, k0}
        return m
