"""Cria os efeitos sonoros do zero, por matemática (nada de banco de sons, então não tem licença de terceiro).

Uso: python3 sons.py <pasta de saída>
Para usar os seus, troque os .wav em assets/sfx mantendo os nomes: pop, clique, tecla e vento.
"""
import math
import random
import struct
import sys
import wave
from pathlib import Path

SR = 48000


def salvar(pasta, nome, dur, f):
    am = [f(i / SR) for i in range(int(dur * SR))]
    pico = max(map(abs, am))
    fim = int(.004 * SR)                                     # apaga os últimos 4 ms para não estalar
    am = [a / pico * .7 * min(1, (len(am) - i) / fim) for i, a in enumerate(am)]
    with wave.open(str(pasta / f"{nome}.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<hh", int(a * 32767), int(a * 32767)) for a in am))


def main(pasta):
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(7)
    # pop: um tom que sobe rápido e some
    salvar(pasta, "pop", .16, lambda t: math.sin(2 * math.pi * (420 * t + 1500 * t * t)) * min(1, t / .003) * math.exp(-t * 34))
    # clique: dois toques secos, apertar e soltar
    toque = lambda t: 0 if t < 0 else (math.sin(2 * math.pi * 1900 * t) * .6 + rnd.uniform(-1, 1) * .5) * min(1, t / .0006) * math.exp(-t * 420)
    salvar(pasta, "clique", .11, lambda t: toque(t) + .6 * toque(t - .062))
    # tecla: um toque só, mais grave e abafado
    salvar(pasta, "tecla", .06, lambda t: (math.sin(2 * math.pi * 620 * t) + rnd.uniform(-1, 1) * .35) * min(1, t / .0008) * math.exp(-t * 170))
    # vento: ruído filtrado que abre e fecha junto com o movimento da câmera
    est = [0.0, 0.0]

    def vento(t, d=.62):
        p = t / d
        corte = 300 + 2600 * math.sin(math.pi * p) ** 2
        k = 1 - math.exp(-2 * math.pi * corte / SR)
        est[0] += k * (rnd.uniform(-1, 1) - est[0])
        est[1] += k * (est[0] - est[1])
        return est[1] * math.sin(math.pi * p) ** 2

    salvar(pasta, "vento", .62, vento)
    print("sons em", pasta)


if __name__ == "__main__":
    main(sys.argv[1])
