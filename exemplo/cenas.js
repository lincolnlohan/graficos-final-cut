// Conteúdo do vídeo de exemplo. Os tempos são os segundos da timeline em que cada palavra é falada.

CENAS["01"] = () => {
  pilula({ t: .9, sai: 4.3, icone: "video", rotulo: "Exemplo", texto: "Gráficos com o Claude" });
};

CENAS["02"] = () => {
  let s = cena({ sai: 12.8, etiqueta: ["Preparação", 5.6], titulo: "Antes@5.7 de@5.8 gravar,@6.0", destaque: ["3 coisas.", 7.3] });
  lista(s, { t: 7.8, itens: [["documento", "Escrever o roteiro", 8.6], ["microfone", "Testar o microfone", 10.1], ["video", "Limpar a lente", 11.5]] });

  s = cena({ sai: 19.3, etiqueta: ["Com o Claude", 13.2], titulo: "Depois,@13.4 eu@13.9 peço@14.2", destaque: ["uma ajuda.", 14.7] });
  chat(s, { t: 13.8, altura: 500, digita: "Faz@15.8 um@16.0 resumo@16.3 deste@16.9 roteiro@17.1", envia: 17.6, msgs: [["eu", "Faz um resumo deste roteiro", 17.8], ["ia", "Resumo pronto.", 18.2]] });
};

CENAS["03"] = () => {
  passos({ nome: "Como funciona", ja: 0, revela: [[1, 23.6], [2, 24.9], [3, 26.9]],
    itens: [["tesoura", "Corte o vídeo"], ["documento", "Exporte o XML"], ["brilho", "Peça os gráficos"]] });

  const s = cena({ sai: 34.8, etiqueta: ["Divisão do trabalho", 28.9], titulo: "Quem@29.0 faz@29.2", destaque: ["o quê.", 29.4] });
  const y = compara(s, { t: 29.2, colunas: [
    { titulo: "Claude", certo: true, itens: [["Gráficos", 29.8], ["Animação", 30.6]] },
    { titulo: "Você", certo: true, itens: [["Corte", 31.8], ["Decisão", 32.4]] }] });
  botao(s, { t: 32.9, texto: "Ele prepara, você decide", y: y + 50 });
};
