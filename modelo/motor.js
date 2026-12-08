// Motor das peças. Todos os tempos são em SEGUNDOS DA TIMELINE do Final Cut (não da peça).
// SCENE e ICONES vêm do gerar.py. Conteúdo do vídeo: cenas.js. Cores: tema.css.
const tl = gsap.timeline({ paused: true });
const el = id => document.getElementById(id);
const cor = nome => getComputedStyle(document.documentElement).getPropertyValue(nome).trim();
const CENAS = {};
const MOVE = "power3.inOut";            // a mesma curva dos keyframes do XML: não mude só aqui
const TOPO = 350, BASE = 1016;          // área útil do painel
let n = 0;
const novo = p => p + n++;

function L(t) {                          // tempo da timeline -> tempo da peça
  if (!Number.isFinite(t) || t < SCENE.start - .001 || t > SCENE.end + .001) throw new Error(`Peça ${SCENE.id}: tempo ${t} fora de ${SCENE.start} a ${SCENE.end}`);
  return Math.max(0, +(t - SCENE.start).toFixed(5));
}
function cabe(y, oque) { if (y > BASE) throw new Error(`Peça ${SCENE.id}: ${oque} passa do fim do painel (${Math.round(y)} > ${BASE})`); return y; }
const por = (onde, html) => el(onde).insertAdjacentHTML("beforeend", html);
// "Três@1.5 passos@1.8" -> [["Três", 1.5], ["passos", 1.8]]
const palavras = s => s.trim().split(/\s+/).map(p => { const k = p.lastIndexOf("@"); if (k < 1) throw new Error(`Peça ${SCENE.id}: faltou o tempo em "${p}" (use palavra@segundos)`); return [p.slice(0, k), +p.slice(k + 1)]; });

// ---------- ícones ----------
const traco = (d, w = 2.2) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
const desenho = nome => { if (!ICONES[nome]) throw new Error(`Ícone "${nome}" não existe. Tem: ${Object.keys(ICONES).join(", ")}`); return ICONES[nome]; };
const icone = (nome, classe = "") => `<span class="icone ${classe}">${traco(desenho(nome))}</span>`;
const check = (id, errado) => `<span class="check a ${errado ? "x" : ""}" id="${id}">${traco(errado ? '<path d="M7 7l10 10M17 7L7 17"/>' : '<path d="M5 12.5l4.5 4.5L19 7.5"/>', 3.4)}</span>`;

// ---------- sons (volume baixo de propósito: eles acompanham, não chamam atenção) ----------
const SOM = { pop: [.10, .16], clique: [.10, .11], tecla: [.05, .06], vento: [.09, .62] };   // [volume, duração]
let nSom = 0;
function som(nome, t) {
  const [vol, d] = SOM[nome], dur = Math.min(d, +(SCENE.end - t).toFixed(3));
  if (dur < .05) return;
  por("root", `<audio id="som${nSom}" class="clip" src="assets/sfx/${nome}.wav" data-start="${L(t)}" data-duration="${dur}" data-track-index="${20 + nSom++ % 8}" data-volume="${vol}"></audio>`);
}

// ---------- movimentos ----------
const anima = (s, de, para, t) => tl.fromTo(s, de, para, L(t));
const palavra = (s, t) => anima(s, { opacity: 0, filter: "blur(10px)" }, { opacity: 1, filter: "blur(0px)", duration: .28, ease: "power2.out" }, t);
const sobe = (s, t, y = 110) => anima(s, { opacity: 0, y, scale: .96 }, { opacity: 1, y: 0, scale: 1, duration: 1, ease: "back.out(1.15)" }, t);
const desliza = (s, t) => anima(s, { opacity: 0, x: 40 }, { opacity: 1, x: 0, duration: .55, ease: "expo.out" }, t);
const estala = (s, t, mudo) => { anima(s, { opacity: 0, scale: .4 }, { opacity: 1, scale: 1, duration: .45, ease: "back.out(2)" }, t); if (!mudo) som("pop", t); };
const some = (s, t) => tl.to(s, { opacity: 0, filter: "blur(8px)", duration: .3, ease: "power2.in" }, L(t));

// ---------- câmera ----------
// N = câmera cheia | C = câmera no cartão da esquerda | X = fundo fechado (tela dos passos)
// Aqui só se move o "buraco" do fundo. A câmera se move no Final Cut, pelos keyframes que o entregar.py grava.
const buraco = (x, y, w, h, r) => `path(evenodd, "M0 0 H1920 V1080 H0 Z M${x + r} ${y} H${x + w - r} A${r} ${r} 0 0 1 ${x + w} ${y + r} V${y + h - r} A${r} ${r} 0 0 1 ${x + w - r} ${y + h} H${x + r} A${r} ${r} 0 0 1 ${x} ${y + h - r} V${y + r} A${r} ${r} 0 0 1 ${x + r} ${y} Z")`;
const FORMA = { N: buraco(-2, -2, 1924, 1084, .01), C: buraco(64, 64, 820, 952, 44), X: buraco(473.9, 539.9, .2, .2, .05) };
const inicial = SCENE.moves.length ? SCENE.moves[0][2] : "N";
gsap.set("#fundo-caixa", { clipPath: FORMA[inicial], y: 0 });
gsap.set(["#cam-sombra", "#cam-borda"], { opacity: inicial === "C" ? 1 : 0 });
SCENE.moves.forEach(([t, d, de, para]) => {
  const cx = "#fundo-caixa", borda = ["#cam-sombra", "#cam-borda"];
  if (d < .05) { tl.set(cx, { clipPath: FORMA[para], y: 0 }, L(t)); tl.set(borda, { opacity: para === "C" ? 1 : 0 }, L(t)); return; }
  som("vento", t);
  if (de === "N" && para === "X") { tl.set(cx, { clipPath: FORMA.X, y: 1090 }, L(t)); tl.fromTo(cx, { y: 1090 }, { y: 0, duration: d, ease: MOVE, immediateRender: false }, L(t)); }
  else if (de === "X" && para === "N") { tl.fromTo(cx, { y: 0 }, { y: -1090, duration: d, ease: MOVE, immediateRender: false }, L(t)); tl.set(cx, { clipPath: FORMA.N, y: 0 }, L(Math.min(t + d, SCENE.end))); }
  else {
    tl.fromTo(cx, { clipPath: FORMA[de] }, { clipPath: FORMA[para], duration: d, ease: MOVE, immediateRender: false }, L(t));
    if (para === "C") tl.to(borda, { opacity: 1, duration: .25 * d, ease: "power2.out" }, L(t + d * .75));
    else tl.to(borda, { opacity: 0, duration: .15, ease: "power2.out" }, L(t));
  }
});

// ---------- blocos do painel ----------
// Cada bloco recebe a cena, devolve o y onde terminou e aceita y para começar mais embaixo.

// cena({ sai, etiqueta: ["Dica 1", t], titulo: "Comece@t pelo@t", destaque: ["básico.", t] }) -> id da cena
function cena({ sai, etiqueta, titulo, destaque }) {
  const s = novo("cena"), w = palavras(titulo);
  por("palco", `<div class="cena" id="${s}"><div class="etiqueta a" id="${s}-e"><i></i>${etiqueta[0]}</div>
    <div class="titulo" style="top:158px">${w.map(([x], i) => `<span class="a" id="${s}-w${i}">${x}</span>`).join(" ")}</div>
    <div class="titulo" style="top:246px"><span class="marca a" id="${s}-d">${destaque[0]}</span></div></div>`);
  desliza(`#${s}-e`, etiqueta[1]); w.forEach(([, t], i) => palavra(`#${s}-w${i}`, t)); palavra(`#${s}-d`, destaque[1]);
  some("#" + s, sai);
  return s;
}

// lista(s, { t, itens: [["icone", "Texto", t, "linha menor opcional"]], check: true })
function lista(s, { t, itens, check: comCheck = true, y = TOPO }) {
  const c = novo("lista"), h = itens.length * 118 + 40;
  por(s, `<div class="cartao a" id="${c}" style="left:964px;top:${y}px;width:892px;height:${h}px;padding:20px 36px">${itens.map(([ic, tx, , sub], i) =>
    `<div class="linha a" id="${c}-l${i}">${icone(ic)}<div>${tx}${sub ? `<small>${sub}</small>` : ""}</div>${comCheck ? `<span class="fim">${check(`${c}-k${i}`)}</span>` : ""}</div>`).join("")}</div>`);
  sobe("#" + c, t);
  itens.forEach(([, , ti], i) => { desliza(`#${c}-l${i}`, ti); if (comCheck) estala(`#${c}-k${i}`, ti + .25); else som("pop", ti); });
  return cabe(y + h, "a lista");
}

// chat(s, { t, nome, altura, msgs: [["eu" | "ia", "Texto", t]], digita: "Faz@t um@t resumo@t", envia: t })
function chat(s, { t, nome = "Claude", altura = 560, msgs = [], digita, envia, y = TOPO }) {
  const c = novo("chat"), w = digita ? palavras(digita) : [];
  if (digita && !envia) throw new Error(`Peça ${SCENE.id}: o chat com "digita" precisa de "envia"`);
  por(s, `<div class="cartao chat a" id="${c}" style="left:964px;top:${y}px;width:892px;height:${altura}px"><div class="cab">${icone("brilho")}<b>${nome}</b></div>
    <div class="msgs">${msgs.map(([q, tx], i) => `<div class="msg ${q} a" id="${c}-m${i}">${tx}</div>`).join("")}</div>
    ${digita ? `<div class="campo"><span class="texto" id="${c}-tx">${w.map(([x], i) => `<span class="letra" id="${c}-d${i}">${x}<u></u></span>`).join(" ")}</span><span id="${c}-env">${icone("enviar", "inverso")}</span></div>` : ""}</div>`);
  sobe("#" + c, t);
  w.forEach(([, ti], i) => { const a = `#${c}-d${i}`, prox = i + 1 < w.length ? w[i + 1][1] : envia;
    tl.set(a, { opacity: 1 }, L(ti)); tl.set(a + " u", { opacity: 1 }, L(ti)); tl.set(a + " u", { opacity: 0 }, L(prox)); if (i % 2 === 0) som("tecla", ti); });
  if (digita) { tl.to(`#${c}-env`, { scale: .86, duration: .1, yoyo: true, repeat: 1, ease: "power2.inOut" }, L(envia)); som("clique", envia);
    if (msgs.some(m => m[2] >= envia)) tl.to(`#${c}-tx`, { opacity: 0, y: -40, duration: .25, ease: "power2.in" }, L(envia + .15)); }
  msgs.forEach(([, , ti], i) => { anima(`#${c}-m${i}`, { opacity: 0, y: 24, scale: .94 }, { opacity: 1, y: 0, scale: 1, duration: .5, ease: "back.out(1.4)" }, ti); som("pop", ti); });
  return cabe(y + altura, "o chat");
}

// compara(s, { t, colunas: [{ titulo, certo: true, itens: [["Texto", t]] }, { titulo, certo: false, itens: [...] }] })
function compara(s, { t, colunas, y = TOPO }) {
  const h = 60 + 64 + Math.max(...colunas.map(c => c.itens.length)) * 92;
  colunas.slice(0, 2).forEach(({ titulo, certo, itens }, k) => {
    const c = novo("col");
    por(s, `<div class="cartao estreito col a" id="${c}" style="left:${964 + k * 462}px;top:${y}px;width:430px;height:${h}px;padding:32px"><div class="cab">${titulo}</div>${itens.map(([tx], i) => `<div class="linha a" id="${c}-l${i}">${check(`${c}-k${i}`, !certo)}<div>${tx}</div></div>`).join("")}</div>`);
    sobe("#" + c, t + k * .2);
    itens.forEach(([, ti], i) => { desliza(`#${c}-l${i}`, ti); estala(`#${c}-k${i}`, ti + .15); });
  });
  return cabe(y + h, "a comparação");
}

// fluxo(s, [["icone", "Nome", "linha menor", t], ...])  sempre 3 caixas
function fluxo(s, nos, y = TOPO + 20) {
  if (nos.length !== 3) throw new Error(`Peça ${SCENE.id}: o fluxo tem 3 caixas`);
  nos.forEach(([ic, b, m, t], i) => {
    const c = novo("no"), x = 964 + i * 321;
    if (i) { const a = novo("seta"); por(s, `<svg class="seta a" id="${a}" style="left:${x - 63}px;top:${y + 150}px" viewBox="0 0 64 30"><path d="M2 15h52M44 5l12 10-12 10" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>`);
      anima("#" + a, { opacity: 0, scaleX: 0, transformOrigin: "0% 50%" }, { opacity: 1, scaleX: 1, duration: .4, ease: "power2.out" }, Math.max(t - .3, SCENE.start)); }
    por(s, `<div class="cartao estreito no a" id="${c}" style="left:${x}px;top:${y}px">${icone(ic)}<b>${b}</b><small>${m}</small></div>`);
    sobe("#" + c, t, 80); som("pop", t + .2);
  });
  return cabe(y + 330, "o fluxo");
}

// botao(s, { t, texto, y })  a conclusão da cena
function botao(s, { t, texto, y }) {
  const b = novo("botao");
  por(s, `<div class="botao-faixa" style="top:${y}px"><div class="botao a" id="${b}">${texto}</div></div>`);
  anima("#" + b, { opacity: 0, scale: .6, y: 20 }, { opacity: 1, scale: 1, y: 0, duration: .6, ease: "back.out(1.6)" }, t); som("pop", t);
  return cabe(y + 84, "o botão");
}

// pilula({ t, sai, icone, rotulo, texto })  por cima da câmera cheia: a peça não precisa de movimento de câmera
function pilula({ t, sai, icone: ic, rotulo = "", texto }) {
  const p = novo("pilula");
  por("palco", `<div class="pilula-faixa"><div class="pilula a" id="${p}">${icone(ic)}<span>${rotulo ? `<em>${rotulo}</em>` : ""}${texto}</span></div></div>`);
  anima("#" + p, { opacity: 0, y: 60, scale: .92 }, { opacity: 1, y: 0, scale: 1, duration: .8, ease: "back.out(1.3)" }, t); som("pop", t + .1);
  tl.to("#" + p, { opacity: 0, y: 40, filter: "blur(8px)", duration: .35, ease: "power2.in" }, L(sai));
}

// passos({ nome, itens: [["icone", "Texto"]], ja: 0, revela: [[1, t], [2, t]] })
// Tela cheia. "ja" = quantos passos já foram mostrados antes desta peça. Entra e sai junto com o fundo fechado (X) da câmera:
// cada chamada usa o próximo trecho X dos movimentos da peça.
let usados = 0;
function passos({ nome, itens, ja = 0, revela = [] }) {
  const k = itens.length;
  if (k < 2 || k > 5) throw new Error("passos: de 2 a 5 itens");
  const trechos = []; if (inicial === "X") trechos.push([null, SCENE.moves[0]]);
  SCENE.moves.forEach((m, i) => { if (m[3] === "X") trechos.push([m, SCENE.moves[i + 1] || null]); });
  const tr = trechos[usados++]; if (!tr) throw new Error(`Peça ${SCENE.id}: passos() precisa de um movimento de câmera para X`);
  const [ent, sai] = tr, s = novo("passos"), w = 1660 / k, X = i => 130 + w * (i - .5), x0 = X(1), vao = X(k) - x0, prog = p => (Math.max(p, 1) - 1) / (k - 1);
  const tit = p => p ? `<span class="marca">Passo ${p}</span> ${itens[p - 1][1]}` : `${k} passos`, telas = [ja, ...revela.map(r => r[0])];
  por("palco", `<div class="cena" id="${s}"><div class="p-nome">${nome}</div>
    ${telas.map((p, i) => `<div class="p-titulo a ${p && itens[p - 1][1].length > 32 ? "longo" : ""}" id="${s}-t${i}">${tit(p)}</div>`).join("")}
    ${itens.map(([ic, tx], i) => `<div class="passo" id="${s}-p${i + 1}" style="left:${X(i + 1) - 150}px"><div class="p-caixa"><b class="feito"></b><b class="atual"></b>${traco(desenho(ic), 1.8)}${check(`${s}-k${i + 1}`)}</div><div class="p-num">${i + 1}</div><div class="p-texto">${tx}</div></div>`).join("")}
    <div class="p-barra" style="left:${x0}px;width:${vao}px"></div><div class="p-barra cheia" id="${s}-b" style="left:${x0}px;width:${vao}px"></div><div class="p-bola" id="${s}-o" style="left:${x0 - 16}px"></div></div>`);
  const claro = cor("--sobre-fundo"), vivo = cor("--destaque");
  const modo = { atual: { e: 1.16, a: 1, f: 0, b: 0, c: vivo }, feito: { e: 1, a: 0, f: 1, b: 0, c: claro }, oculto: { e: 1, a: 0, f: 0, b: 9, c: claro } };
  const aplica = (p, m, t) => {
    const v = modo[m], q = c => `#${s}-p${p} ${c}`, vai = (c, props, ease = "power3.out") => t === null ? gsap.set(q(c), props) : tl.to(q(c), { ...props, duration: .6, ease }, L(t));
    vai(".p-caixa", { scale: v.e }, "back.out(1.6)"); vai(".atual", { opacity: v.a }); vai(".feito", { opacity: v.f });
    vai(".p-caixa > svg", { filter: `blur(${v.b}px)`, opacity: v.b ? .6 : 1 }); vai(".p-texto", { filter: `blur(${v.b}px)`, opacity: v.b ? .75 : 1, color: v.c }); vai(".p-num", { opacity: v.b ? .6 : 1, color: v.c });
  };
  const barra = (p, t) => { const a = { scaleX: prog(p), transformOrigin: "0% 50%" }, b = { x: prog(p) * vao };
    if (t === null) { gsap.set(`#${s}-b`, a); gsap.set(`#${s}-o`, b); } else { tl.to(`#${s}-b`, { ...a, duration: .7, ease: MOVE }, L(t)); tl.to(`#${s}-o`, { ...b, duration: .7, ease: MOVE }, L(t)); } };
  for (let i = 1; i <= k; i++) { aplica(i, i < ja ? "feito" : i === ja ? "atual" : "oculto", null); if (i < ja) gsap.set(`#${s}-k${i}`, { opacity: 1 }); }
  barra(ja, null); gsap.set(`#${s}-t0`, { opacity: 1 });
  revela.forEach(([p, t], i) => {
    aplica(p, "atual", t); if (p > 1) { aplica(p - 1, "feito", t); estala(`#${s}-k${p - 1}`, t + .1, true); }
    barra(p, t); tl.to(`#${s}-t${i}`, { opacity: 0, filter: "blur(10px)", duration: .2 }, L(Math.max(t - .15, SCENE.start))); palavra(`#${s}-t${i + 1}`, t + .06); som("pop", t);
  });
  if (ent && ent[2] === "N") { gsap.set("#" + s, { y: 1090 }); tl.to("#" + s, { y: 0, duration: ent[1], ease: MOVE }, L(ent[0])); }
  else if (ent) anima("#" + s, { opacity: 0, filter: "blur(10px)" }, { opacity: 1, filter: "blur(0px)", duration: .35 }, ent[0] + ent[1] * .8);
  if (ent && ja === 0) for (let i = 1; i <= k; i++) anima(`#${s}-p${i}`, { opacity: 0, y: 70 }, { opacity: 1, y: 0, duration: .6, ease: "back.out(1.5)" }, ent[0] + .25 + i * .09);
  if (sai) { if (sai[3] === "N") tl.to("#" + s, { y: -1090, duration: sai[1], ease: MOVE }, L(sai[0])); else tl.to("#" + s, { opacity: 0, filter: "blur(8px)", duration: .25, ease: "power2.in" }, L(Math.max(sai[0] - .15, SCENE.start))); }
}
