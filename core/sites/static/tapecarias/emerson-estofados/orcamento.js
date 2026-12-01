const pedido = document.querySelector('#pedido');
const detalhes = pedido.querySelector('#detalhes');
const peca = pedido.querySelector('#peca');

pedido.addEventListener('change', () => {
  detalhes.placeholder = pedido.elements.servico.value === 'Reforma'
    ? 'Ex.: sofá de três lugares, trocar o tecido'
    : 'Ex.: cabeceira de 1,60 m de largura';
});

pedido.addEventListener('submit', (event) => {
  event.preventDefault();
  const descricao = pedido.elements.servico.value === 'Reforma'
    ? 'uma reforma'
    : 'uma peça sob medida';
  const mensagem = [
    'Olá, Emerson! Gostaria de um orçamento para ' + descricao + '.',
    'Peça: ' + peca.value + '.',
    detalhes.value.trim(),
  ].filter(Boolean).join('\n');
  const destino = new URL(pedido.action);
  destino.searchParams.set('text', mensagem);
  window.location.assign(destino.href);
});
