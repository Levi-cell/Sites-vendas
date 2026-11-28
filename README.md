# Venda de sites

Criamos e mantemos sites para negócios locais. Salões e confeitarias têm vitrines organizadas por nicho. A primeira vitrine é o [Fio de Sol](https://fiodesol.3esltech.com/). A oferta e as etapas de atendimento estão no [modelo de negócio](MODELO-DE-NEGOCIO.md).

| Onde trabalhar | O que contém |
| --- | --- |
| [plataforma](plataforma/README.md) | Aplicação Django, testes e configuração de produção. Cada cliente tem uma pasta em `plataforma/sites/<nicho>/<marca>/`. |
| [Planilhas](plataforma/Planilhas/) e [Chatbots](plataforma/Chatbots/) | Extensões organizadas pelo mesmo nicho e marca do site. O código fica junto da respectiva empresa. |
| [comercial](comercial/operacao.md) | Processo de venda e roteiro de atendimento. |
| [demo](demo/) e [catálogo original](sites/catalogo-trancas/) | Protótipos visuais que deram origem ao Fio de Sol. |
| [operacoes](operacoes/) | Publicação de uma revisão do GitHub e retorno a uma versão anterior. |

## Desenvolvimento local

Abra `C:\vendedor\Venda de sites` como projeto no PyCharm e use `C:\vendedor\venv\Scripts\python.exe` como interpretador. Execute `main.py` para abrir o site em <http://127.0.0.1:8000/>. Para alterar o Fio de Sol, edite o [cadastro do salão](plataforma/sites/saloes/fiodesol/site.json) e os arquivos correspondentes na plataforma.

## Publicação

1. Implemente a mudança na pasta do negócio e rode os testes locais. Revise o que será incluído com `git diff --cached`.
2. Faça o commit e envie a revisão aprovada à branch `main` de [Levi-cell/Sites-vendas](https://github.com/Levi-cell/Sites-vendas).
3. Na raiz do projeto, execute `./operacoes/publicar.ps1` com a sessão de transporte da Lightsail aberta, ou `./operacoes/publicar.ps1 -DestinoSSH meu-alias` usando o alias configurado no seu SSH. O script confere a revisão com o GitHub e envia o conteúdo versionado para a VM. Veja os [detalhes da implantação e reversão](plataforma/README.md#publicação-e-retorno-de-versão).

O repositório é público. Contatos de clientes, registros de conversa, cobrança, comprovantes, referências de uso interno e arquivos temporários de acesso ficam sob `.local/` no computador. As extensões guardam os dados de trabalho e entregas particulares da empresa na subpasta `privado/` da própria extensão. O Git ignora essas áreas, as preferências locais do PyCharm e os ambientes Python.
