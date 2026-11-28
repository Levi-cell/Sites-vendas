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

Cada site tem seus próprios textos, imagens, canais de contato e domínio na plataforma Django. O Fio de Sol ocupa o subdomínio de demonstração. [Guia da plataforma](plataforma/README.md)

## Confeitarias e extensões

A confeitaria pode contratar um site com sabores, tamanhos e consulta de encomenda por WhatsApp. A vitrine demonstrativa é [Mesa de Amora](plataforma/sites/confeitarias/mesa-de-amora/site.json). O orçamento depende do catálogo e das entregas combinadas.

Planilhas e chatbots são extensões opcionais da criação de sites. A planilha de precificação é entregue em particular, com insumos e margens que a confeitaria autorizar. O chatbot pode atender dúvidas e encaminhar consultas quando houver escopo e canal aprovados. A proposta discrimina implantação, manutenção e eventuais custos de cada extensão.

Os modelos de planilha e suas fontes ficam em `.local/privado/extensoes/`. O catálogo pode oferecer aos visitantes um PDF de receitas que o estabelecimento aprove.
