'use strict';

const agenda = document.getElementById('agenda');
const servico = document.getElementById('servico');
const periodo = document.getElementById('periodo');
const referencia = document.getElementById('referencia');
const whatsapp = document.getElementById('whatsapp');
const mensagem = document.getElementById('mensagem');
const retorno = document.getElementById('retorno');
const textos = JSON.parse(document.getElementById('textos-consulta').textContent);
const telefone = agenda.dataset.whatsapp;
const destinoWhatsApp = /^[1-9][0-9]{7,14}$/.test(telefone) ? telefone : '';

if (destinoWhatsApp) {
  document.getElementById('agenda-desc').textContent = textos.with_contact;
}

function atualizarPedido() {
  const nomeDoServico = servico.value.toLocaleLowerCase(document.documentElement.lang);
  const preferencia = periodo.value ? ' ' + periodo.value : '';
  mensagem.value = textos.opening + ' ' + nomeDoServico + preferencia + '.';
  if (referencia.value) {
    mensagem.value += ' ' + textos.reference + ' ' + referencia.value + '.';
  }
  whatsapp.href = 'https://wa.me/' + destinoWhatsApp + '?text=' + encodeURIComponent(mensagem.value);
  retorno.textContent = '';
}

document.querySelectorAll('[data-open]').forEach(botao => {
  botao.addEventListener('click', () => {
    servico.selectedIndex = 0;
    if (botao.dataset.open) servico.value = botao.dataset.open;
    periodo.selectedIndex = 0;
    referencia.selectedIndex = 0;
    atualizarPedido();
    agenda.showModal();
    if (botao.hasAttribute('data-referencia')) referencia.focus();
  });
});

servico.addEventListener('change', atualizarPedido);
periodo.addEventListener('change', atualizarPedido);
referencia.addEventListener('change', atualizarPedido);
document.getElementById('fechar').addEventListener('click', () => agenda.close());
document.getElementById('copiar').addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(mensagem.value);
    retorno.textContent = textos.copied;
  } catch {
    mensagem.focus();
    mensagem.select();
    try {
      retorno.textContent = document.execCommand('copy') ? textos.copied : textos.manual_copy;
    } catch {
      retorno.textContent = textos.manual_copy;
    }
  }
});
