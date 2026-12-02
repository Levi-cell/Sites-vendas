# Código dos sites, planilhas e chatbots

| Pasta | Conteúdo |
| --- | --- |
| [sites/marcas](sites/marcas/) | Cadastro de cada empresa. |
| [sites/templates](sites/templates/) e [sites/static](sites/static/) | Em ambas, abra primeiro o nicho e depois a empresa. |
| [sites/vitrines](sites/vitrines/) | Back-end Python dos sites. [views.py](sites/vitrines/views.py) atende a requisição e monta a página. [registro.py](sites/vitrines/registro.py) carrega os cadastros das empresas. |
| [config](config/) | [urls.py](config/urls.py) define as rotas do Django. [settings.py](config/settings.py) configura o projeto. |
| [planilhas](planilhas/) e [chatbots](chatbots/) | Código de cada extensão, por nicho e empresa. |
| [deploy](deploy/) | Preparação da versão e configuração dos serviços da VM. |

As imagens e os PDFs de cada site ficam em [midias/sites](../midias/sites/). Para executar o projeto, testar uma empresa ou criar outra marca, abra o [guia de desenvolvimento](../documentacao/desenvolvimento.md).

## Publicação e retorno de versão

Consulte o [guia de publicação](../documentacao/publicacao.md) para enviar uma revisão conferida do GitHub à VM ou voltar a uma revisão anterior.
