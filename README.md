# Venda de sites

Abra esta pasta como projeto no PyCharm. Para ver o site no computador, execute [main.py](main.py) com o interpretador `C:\vendedor\venv\Scripts\python.exe`. Para ver a demonstração online, abra o [Fio de Sol](https://fiodesol.3esltech.com/).

## Onde encontro cada coisa?

| Quero… | Abrir |
| --- | --- |
| Trocar uma foto, um logo ou o PDF de um site | [midias/sites](midias/sites/) → nicho → empresa. Exemplos: [Fio de Sol](midias/sites/saloes/fiodesol/) e [Mesa de Amora](midias/sites/confeitarias/mesa-de-amora/). |
| Mudar um texto, serviço, produto ou botão de contato | [plataforma/sites](plataforma/sites/) → nicho → empresa → `site.json`. |
| Alterar o código das páginas | [plataforma](plataforma/README.md). O HTML fica em `templates`, o CSS e o JavaScript em `static` e o código Python em `vitrines`. |
| Trabalhar na planilha ou no chatbot de uma empresa | [plataforma/Planilhas](plataforma/Planilhas/) ou [plataforma/Chatbots](plataforma/Chatbots/) → mesmo nicho → mesma empresa. |
| Entender os preços e a ordem das ofertas | [Modelo de negócio](MODELO-DE-NEGOCIO.md). Primeiro vendemos o site. Planilha e chatbot são propostas posteriores, quando houver interesse. |
| Atender um cliente ou consultar os contatos | [comercial](comercial/). No computador, a lista atual é `prospeccao-saloes-consolidada.xlsx`, nesta pasta. As outras duas listas ficam em `comercial/prospeccao/`. |
| Aprender a rodar o projeto, publicar uma versão ou rever as demos antigas | [documentacao](documentacao/README.md). Os scripts de publicação ficam em [operacoes](operacoes/). |

Os arquivos que contêm dados de clientes ficam no computador. Cada extensão tem sua própria pasta `privado/` para os dados de trabalho e a entrega ao cliente. A pasta `.local/` reúne histórico comercial, referências, testes e arquivos temporários da operação. `.git/` e `.idea/` são usadas pelo Git e pelo PyCharm.
