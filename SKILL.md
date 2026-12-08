---
name: graficos-final-cut
description: Cria gráficos animados para vídeos em que a pessoa fala para a câmera e entrega tudo pronto no Final Cut Pro (peças com transparência, sons e XML com a câmera animada). Use quando pedirem gráficos, motion, animações, cards, lista na tela, passos de tutorial ou pílula com texto para um vídeo, quando mandarem um XML do Final Cut (.fcpxml ou .fcpxmld) pedindo gráficos, ou para instalar, testar ou mudar o tema desta skill. Não corta o vídeo.
---

# Gráficos no Final Cut

A câmera encolhe e vira um cartão à esquerda; à direita, o gráfico se monta palavra por palavra, no tempo da fala. A animação é HTML renderizado pelo HyperFrames com fundo transparente. A câmera é movida no próprio Final Cut, por keyframes no XML, então a cor e o corte da pessoa continuam intactos.

`<skill>` é a pasta deste arquivo. `<trabalho>` é a pasta criada para cada vídeo.

**Como conversar:** quem usa é criador de conteúdo, nem sempre técnico. Fale simples, no idioma da pessoa. Rode os comandos você mesmo. O que for manual (Final Cut, senha) vai em passos numerados, no chat. Você prepara, a pessoa decide.

## 0. Conferir a instalação (primeira vez)
`zsh <skill>/scripts/verificar.sh`. Se faltar algo, diga o que vai instalar (o modelo do Whisper baixa 1,6 GB), espere o ok e rode `zsh <skill>/scripts/instalar.sh`. Homebrew e ferramentas do Xcode pedem a senha do Mac: quem instala é a pessoa.

**Teste sem vídeo real:** `python3 <skill>/exemplo/criar_exemplo.py <pasta nova>`, depois os passos 5 e 6 na pasta de trabalho que ele criar. `exemplo/cenas.js` e `exemplo/pecas.json` são o melhor modelo de como escrever uma peça.

## 1. Pedir o material
1. A pasta do vídeo.
2. O XML do corte **terminado** (Final Cut › Arquivo › Exportar XML).
3. O vídeo exportado desse mesmo corte, em 16:9.

Se o corte ainda vai mudar, espere: os tempos dos gráficos são os dele.

## 2. Preparar
```bash
python3 <skill>/scripts/novo_projeto.py "<pasta do vídeo>" "<XML>" "<vídeo de referência>"
python3 <skill>/scripts/transcrever.py "<vídeo de referência>" "<trabalho>"
python3 <skill>/scripts/rosto.py "<vídeo de referência>" 10 60 120 200
```
- `<trabalho>` = `<pasta do vídeo>/Graficos Claude/trabalho`.
- `rosto.py`: use tempos em que a pessoa está em tela cheia, olhando para a câmera. Copie o resultado para `"rosto"` no `projeto.json`.
- `palavras.txt` tem o tempo de cada palavra; `roteiro.txt` é o texto para ler.

## 3. Planejar e PARAR
Leia o roteiro inteiro e proponha uma tabela: tempo, tipo de gráfico, o que aparece escrito, câmera. Espere o ok antes de escrever as peças.

Onde cabe gráfico:
- Explicação, lista, passo a passo, comparação, pedido para uma IA. É onde ver ajuda a entender.
- Não em tudo. Deixe respiros com a câmera cheia, e nunca por cima de tela gravada ou B-roll (o `gerar.py` avisa).
- O texto da tela resume a fala, não repete a frase. Só use números, nomes e dados que a pessoa disse ou mandou. Dado inventado para ilustrar leva "exemplo" escrito.
- A transcrição erra nomes próprios ("Claude" vira "Cloud"). Confira a grafia.

## 4. Escrever as peças
Em `projeto.json`, uma entrada por peça:
```json
{"id": "02", "nome": "Antes de gravar", "inicio": 5.0, "fim": 20.6, "camera": [[5.0, 0.9, "N", "C"], [19.6, 0.9, "C", "N"]]}
```
`camera` = `[início, duração, de, para]`, tudo em segundos da timeline. Estados:

| Estado | O que é | Movimento |
|---|---|---|
| `N` | câmera cheia | N→C em 0,9 a 1,0 s; C→N em 0,9 s |
| `C` | câmera no cartão, painel à direita | |
| `X` | fundo fechado, para `passos` | N→X e X→N em 0,5 s; X→C em 0,7 s; C→X em 0,5 s |

- Um movimento entre N e C não pode atravessar um corte: a imagem pularia no meio. Comece logo depois do corte.
- A peça começa e termina em N. Para terminar em C, o fim tem que cair exatamente num corte.
- Ideias em sequência: mantenha a câmera no cartão e troque só a cena. Não fique entrando e saindo.
- Pílula: `"camera": []`.

Em `cenas.js`, uma função por id:
```js
CENAS["02"] = () => {
  const s = cena({ sai: 12.8, etiqueta: ["Preparação", 5.6], titulo: "Antes@5.7 de@5.8 gravar,@6.0", destaque: ["3 coisas.", 7.3] });
  const y = lista(s, { t: 7.8, itens: [["documento", "Escrever o roteiro", 8.6], ["microfone", "Testar o microfone", 10.1, "linha menor, opcional"]] });
  botao(s, { t: 11.5, texto: "A conclusão da cena", y: y + 50 });
};
```

| Bloco | Receita |
|---|---|
| `lista(s, {t, itens: [[icone, texto, t, sub?]], check})` | até 5 itens, uns 32 caracteres cada. `check: false` tira os checks |
| `chat(s, {t, nome, altura, msgs: [["eu"\|"ia", texto, t]], digita: "Faz@1.2 isso@1.5", envia})` | `digita` e `msgs` são opcionais |
| `compara(s, {t, colunas: [{titulo, certo, itens: [[texto, t]]}, {...}]})` | 2 colunas, uns 16 caracteres por item |
| `fluxo(s, [[icone, nome, sub, t], ...])` | 3 caixas |
| `botao(s, {t, texto, y})` | a conclusão, no fim da cena |
| `pilula({t, sai, icone, rotulo, texto})` | sem `cena` |
| `passos({nome, itens: [[icone, texto]], ja, revela: [[n, t]]})` | sem `cena`, de 2 a 5 itens. `ja` = quantos já apareceram em peças anteriores |

Ícones: os nomes estão em `icones.json`. Para um novo, acrescente um desenho de traço em viewBox 24x24.

Tempo:
- Cada coisa entra na palavra que a nomeia (`palavras.txt`).
- Depois de N→C, a etiqueta e o título entram a partir de 0,6 s do começo do movimento. Antes disso a câmera ainda está embaixo deles.
- `sai` da cena: 0,2 a 0,3 s antes de C→N, ou antes da próxima cena.
- Deixe cada texto na tela por pelo menos 0,5 s + 0,3 s por palavra.
- Título em até 22 caracteres por linha.

## 5. Conferir
```bash
cd "<trabalho>"
python3 gerar.py                          # confere tempos e cortes, gera as peças
python3 renderizar.py checar              # erro de código e texto saindo da tela
python3 gerar.py --previa 02 && python3 renderizar.py previa 02    # MP4 com o vídeo da pessoa por baixo
python3 renderizar.py rascunho 02 && python3 conferir.py 02 5.4 8 12 20.2   # quadros para você olhar
```
Olhe as imagens do `conferir.py` de verdade: texto cortado, rosto fora do centro, borda preta, palavra errada. Inclua quadros no meio dos movimentos de câmera.

Mostre a prévia de uma peça e espere o ok antes de renderizar todas. Os "avisos de leitura" são sugestões: estique o texto se a fala permitir.

## 6. Entregar
```bash
python3 renderizar.py final               # cerca de 2 a 4 s de render por segundo em 1080p, 6 a 10 em 4K
python3 entregar.py
```
Passe para a pessoa:
1. Final Cut › Arquivo › Importar › XML › `Graficos Claude/<nome> - com gráficos.fcpxml`.
2. Abra o projeto novo (o original não muda) e assista a uma entrada e uma saída de câmera.
3. Não mova nem renomeie a pasta `Graficos Claude`: o projeto usa os arquivos dela.

Ajuste depois da entrega: mude `cenas.js` ou `projeto.json`, rode `gerar.py`, `renderizar.py final <id>` e `entregar.py`, e importe de novo. Quando a pessoa aprovar, ofereça apagar `trabalho/renders`, que duplica os arquivos grandes.

## Tema
Cores e fonte: só em `tema.css`. Mudou a pedido da pessoa? Pergunte se vale para sempre e, se sim, copie para `~/.graficos-final-cut/tema.css`. Confira o contraste entre `--destaque` e `--destaque-tinta`, e entre `--destaque` e o fundo.

## Se algo der errado
- **Preto em volta da câmera durante o movimento:** a curva do `motor.js` (`MOVE`) e a do `comum.py` (`curva`) precisam ser iguais, assim como `CARTAO` e o buraco `C`.
- **"já tem Transformar com keyframes":** a pessoa animou aquele clipe. Mude o gráfico de lugar ou peça para ela tirar os keyframes.
- **Som alto ou baixo demais:** `sons_db` no `projeto.json` (ex.: -4) e `entregar.py --so-xml`.
- **Multicam:** o Transformar vai dentro do ângulo (`mc-source`), porque o clipe multicam não aceita. O `entregar.py` já faz isso.
