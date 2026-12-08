# Gráficos no Final Cut com o Claude

Uma skill para o Claude Code que cria os gráficos animados de um vídeo em que você fala para a câmera e devolve tudo pronto no Final Cut Pro: as animações com transparência, os sons e a câmera se movendo junto.

![Exemplo da animação: a câmera vira um cartão e os gráficos entram ao lado](docs/exemplo.gif)

> **Antes de tudo: eu não inventei isso.** Peguei ideias e ferramentas de outras pessoas, adaptei para o meu jeito de editar e juntei tudo aqui (os [créditos](#créditos) estão no fim). Também não está perfeito: vai ter coisa para ajustar no seu vídeo. Mas é um bom início, e a graça é você mudar até ficar com a sua cara.

## Para quem é

Você precisa de:

- **Mac** (de preferência com chip Apple) e **Final Cut Pro**. Não funciona no Windows, no Premiere nem no DaVinci.
- **Claude Code**, no aplicativo do Claude para Mac ou no terminal.
- Um vídeo **na horizontal (16:9)**, já cortado.
- Espaço em disco: cada segundo de gráfico em 4K ocupa uns 35 a 55 MB.

**O que ela faz:** transcreve a sua fala, sugere onde cabe gráfico, anima cada peça na hora em que você fala a palavra e monta um projeto novo no Final Cut.

**O que ela não faz:** cortar o vídeo, escolher B-roll ou decidir por você. Ela mostra o plano e espera o seu ok.

## Instalar

1. Abra o Terminal e baixe a skill:

   ```bash
   git clone https://github.com/lincolnlohan/graficos-final-cut.git ~/.claude/skills/graficos-final-cut
   ```

2. Abra uma conversa nova no Claude Code e escreva:

   > Confere se a skill graficos-final-cut está pronta para usar e instala o que faltar.

   Ele instala o que falta: ffmpeg, Node.js, Python e o Whisper, que faz a transcrição no próprio Mac (o modelo tem 1,6 GB). O [Homebrew](https://brew.sh) precisa ser instalado por você, porque pede a senha do Mac.

3. Teste sem usar vídeo seu:

   > Cria o vídeo de exemplo da skill graficos-final-cut e faz até a entrega.

   No fim, importe o XML no Final Cut. Se os gráficos aparecerem e a câmera se mover, está tudo certo.

## Usar no seu vídeo

1. No Final Cut, termine o corte. Os gráficos se prendem aos tempos dele: se o corte mudar depois, precisa refazer.
2. Com o projeto selecionado, vá em **Arquivo › Exportar XML**.
3. Exporte também o vídeo desse mesmo corte (**Arquivo › Compartilhar**). Em 1080p já serve, é só para consulta.
4. No Claude Code, escreva:

   > Faz os gráficos do meu vídeo. A pasta é [caminho], o XML é [arquivo] e o vídeo de referência é [arquivo].

5. Ele mostra uma tabela com o que entra e quando. Corte, mude e aprove.
6. Veja a prévia da primeira peça e peça ajustes.
7. No fim, no Final Cut: **Arquivo › Importar › XML** e escolha o arquivo "… - com gráficos.fcpxml". Ele cria um **projeto novo**. O seu original fica como estava.

## Deixar com a sua cara

O estilo padrão é neutro de propósito. Cores e fonte ficam em um arquivo só, o [`modelo/tema.css`](modelo/tema.css). Você pode pedir:

> Troca o destaque para a cor da minha marca, #FF5A36, e a fonte para Montserrat. Salva como meu tema padrão.

O seu tema fica em `~/.graficos-final-cut/tema.css` e vale para os próximos vídeos, mesmo se você atualizar a skill. Os sons também podem ser trocados: são quatro arquivos em `assets/sfx`.

## Os tipos de gráfico

| Tipo | Quando usar |
|---|---|
| **Lista** | você enumera coisas |
| **Chat** | você mostra um pedido para a IA, digitado palavra por palavra |
| **Comparação** | certo e errado, antes e depois, quem faz o quê |
| **Fluxo** | uma coisa leva a outra, em três etapas |
| **Passos** | um tutorial: os próximos ficam embaçados e vão aparecendo |
| **Pílula** | só o nome do assunto, por cima da câmera |

![Tela de passos: o atual em destaque, os feitos com check e o próximo embaçado](docs/passos.jpg)

## Limites conhecidos

- Foi testado em um Mac só. No seu, pode aparecer erro que eu não vi.
- Só funciona em 16:9. Vídeo vertical ainda não.
- Se o clipe já tem keyframes em Transformar, a skill avisa e para. Zoom fixo funciona.
- Em vídeo HDR, os gráficos saem em cor normal (Rec. 709). Confira o brilho.
- A transcrição erra nomes. "Claude" vira "Cloud" com frequência, então confira os textos na tela.
- A animação usa uma versão fixa do HyperFrames (0.8.214), para não quebrar de surpresa.

Deu erro? Cole a mensagem no próprio Claude: com a skill aberta, ele consegue ler o código e corrigir.

## Créditos

- [HyperFrames](https://github.com/heygen-com/hyperframes), da HeyGen (Apache 2.0): transforma HTML em vídeo. É o motor de tudo.
- [GSAP](https://gsap.com) ([licença própria](https://gsap.com/standard-license), gratuita): as animações.
- [whisper.cpp](https://github.com/ggml-org/whisper.cpp) (MIT) e o modelo Whisper, da OpenAI: a transcrição.
- [Tristen O'Brien](https://www.youtube.com/@Tristen_OBrien): a ideia da câmera que vira um cartão, com o gráfico ao lado, veio [deste vídeo](https://www.youtube.com/watch?v=A1ZZhWidkt0).
- [Lucas Leite](https://github.com/LeiteZ/fluxo-de-edicao): o fluxo de edição com o Claude que me ajudou a organizar o meu. Vale conhecer, ele cobre a edição inteira.
- The Memories Mom: a tela de passos embaçados, revelados um por um, veio de um vídeo desse canal.

O código foi escrito com o Claude, a partir dos gráficos que uso no [meu canal](https://www.youtube.com/@olincolnlohan). Os efeitos sonoros são gerados por código, sem banco de sons.

## Licença

[MIT](LICENSE): pode usar, mudar e compartilhar, inclusive em trabalho pago. Só mantenha o aviso de licença.
