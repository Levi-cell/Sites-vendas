# Criação e manutenção de sites

O salão divulga seu trabalho nas redes sociais. Quem toca no link da bio encontra os serviços em uma página própria, escolhe o que gostaria de fazer e leva essa escolha para o WhatsApp do salão. A equipe recebe o pedido e combina horário e condições diretamente com a pessoa.

## Salões de beleza

A oferta inicial atende salões, ateliês de cabelo e profissionais de beleza que divulgam seus serviços nas redes sociais e ainda precisam de um site próprio. O Fio de Sol é um salão fictício. Na demonstração, a pessoa pode escolher um serviço, uma referência e um período antes de abrir a conversa. Na entrega ao cliente, o botão aponta para o canal oficial aprovado pelo salão. [Experimentar o Fio de Sol](https://fiodesol.3esltech.com/)

## O que o salão contrata

| Etapa | Valor | Entrega |
| --- | ---: | --- |
| Criação | R$ 540,90 | Uma página responsiva com os serviços, as fotos autorizadas, a localização e o botão de atendimento. Inclui uma rodada de ajustes na prévia. |
| Manutenção | R$ 67,99 por mês, a partir da publicação | Hospedagem, correções da página e uma rodada mensal de pequenas alterações de fotos, preços ou textos. |

O salão recebe uma proposta separada para novas páginas ou funcionalidades. Cada cliente pode usar seu próprio domínio. A proposta identifica o titular e quem pagará o registro e a renovação, com os respectivos valores e datas.

## Da conversa à publicação

1. **Entender o atendimento.** Conferir as redes e o link da bio do salão. Perguntar o que a equipe costuma explicar pelo WhatsApp e qual serviço gostaria de destacar.
2. **Experimentar no celular.** Mostrar a demonstração. Se houver interesse, preparar a prévia com a identidade do salão e o material que ele autorizou.
3. **Aprovar a proposta.** Confirmar a prévia, o escopo, os valores de criação e manutenção e as condições do domínio por escrito.
4. **Receber e registrar o domínio.** Combinar o Pix em conversa privada e pedir o comprovante. O responsável financeiro confere o crédito na conta. Depois dessa confirmação, o domínio escolhido pode ser registrado no Registro.br em nome do titular combinado.
5. **Publicar e entregar.** Implementar e testar localmente, registrar a versão no GitHub e publicar essa versão na VM. Conferir o domínio em HTTPS, o catálogo e o destino do botão de atendimento no celular e no computador antes de entregar o link.
6. **Manter o site.** A equipe combina com o salão as alterações da rodada mensal e aplica a mesma sequência de teste e publicação.

Cada site tem seus próprios textos, imagens, canais de contato e domínio na plataforma Django. O Fio de Sol ocupa o subdomínio de demonstração. [Guia de desenvolvimento](documentacao/desenvolvimento.md)

## Confeitarias

A confeitaria pode contratar um site com sabores, tamanhos e consulta de encomenda por WhatsApp. O catálogo pode incluir um PDF de receitas que o estabelecimento aprove para publicação. A vitrine demonstrativa é [Mesa de Amora](plataforma/sites/confeitarias/mesa-de-amora/site.json). O orçamento depende do catálogo e das entregas combinadas.

## Ordem das ofertas para todos os nichos

1. **Site.** A prospecção, a demonstração e a primeira proposta têm como objetivo vender o site. A proposta especifica criação, manutenção e condições do domínio.
2. **Planilha.** Depois da venda do site, se o cliente demonstrar interesse em organizar uma tarefa, entender como ele trabalha e oferecer uma planilha em proposta própria. Para uma confeitaria, por exemplo, a planilha pode recalcular o custo de um bolo quando o preço de um ingrediente muda.
3. **Chatbot.** Em uma etapa posterior, se o cliente demonstrar interesse em automatizar o atendimento, identificar as perguntas recorrentes e como a equipe assume a conversa. Apresentar uma proposta específica para o canal e o fluxo combinados.

Cada extensão é opcional. Combinar escopo, implantação, suporte, preço e eventuais custos recorrentes de cada contratação separadamente. O código de cada empresa segue o mesmo nicho e marca de seu site em `plataforma/Planilhas/<nicho>/<marca>/` e `plataforma/Chatbots/<nicho>/<marca>/`. A planilha com os dados da empresa é entregue em particular.
