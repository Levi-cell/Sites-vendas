# Desenvolver e testar um site

## Abrir no computador

No PyCharm, abra `C:\vendedor\Venda de sites`, selecione o interpretador `C:\vendedor\venv\Scripts\python.exe` e execute [main.py](../main.py). O Fio de Sol abre em <http://127.0.0.1:8000/>. Para abrir a Mesa de Amora no mesmo endereço, defina `DJANGO_DEV_SITE=mesa-de-amora` na configuração de execução do PyCharm.

No PowerShell, os comandos abaixo instalam as dependências, conferem a configuração do Django, rodam os testes e iniciam a vitrine escolhida.

```powershell
Set-Location 'C:\vendedor\Venda de sites\plataforma'
& 'C:\vendedor\venv\Scripts\python.exe' -m pip install -r requirements.txt
$env:DJANGO_DEBUG = '1'
$env:DJANGO_DEV_SITE = 'fiodesol'
& 'C:\vendedor\venv\Scripts\python.exe' manage.py check
& 'C:\vendedor\venv\Scripts\python.exe' manage.py test
& 'C:\vendedor\venv\Scripts\python.exe' manage.py runserver 127.0.0.1:8000
```

## O que editar

| Alteração | Onde trabalhar |
| --- | --- |
| Nome, textos, serviços, domínio, telefone e referências às imagens de uma empresa | [plataforma/sites](../plataforma/sites/) → nicho → marca → `site.json`. Reinicie o processo local depois de editar o cadastro. |
| Fotos, PDFs e identidade visual | [midias/sites](../midias/sites/) → nicho → marca. Consulte o [guia de mídias](../midias/README.md). |
| Estrutura das páginas | [plataforma/templates](../plataforma/templates/) → nicho. |
| Estilos e interações comuns às empresas de um nicho | [plataforma/static](../plataforma/static/) → nicho. |
| Validação do cadastro, formulários e atendimento de cada domínio | [plataforma/vitrines](../plataforma/vitrines/). As configurações do Django e as rotas ficam em [config](../plataforma/config/). |

Cada domínio identifica uma única marca. Os sites são carregados a partir dos arquivos versionados e podem funcionar sem banco de dados. Cadastros do formato plano anterior também são reconhecidos. As duas marcas de demonstração usam WhatsApp sem número fixo para que o visitante possa escolher o destinatário. `mesa-de-amora.example` é o domínio interno de teste da confeitaria.

## Criar o cadastro de outra empresa

1. Copie a pasta de uma marca do mesmo nicho em `plataforma/sites/`. Use um identificador único em minúsculas, com letras, números ou hífens. Atualize `slug`, `domains`, textos e o número de WhatsApp no formato internacional com dígitos.
2. Crie `midias/sites/<nicho>/<marca>/` e coloque ali os arquivos autorizados. No cadastro, use referências como `novo-salao/modelos.webp`. A URL pública será `/static/novo-salao/modelos.webp`.
3. Selecione o template do nicho, por exemplo `saloes/inicio.html`. O salão aceita CSS específico com `brand.stylesheet` apontando para um arquivo no espaço da marca. A organização anterior em `plataforma/sites/<nicho>/<marca>/static/<marca>/` continua disponível para os cadastros que a utilizam.
4. Teste a vitrine com `DJANGO_DEV_SITE` igual ao identificador. Confira fotos, contatos e navegação em telas de tamanhos diferentes. Para publicar um domínio novo, veja o [guia de publicação](publicacao.md).

## Planilhas e chatbots

[Planilhas](../plataforma/Planilhas/) e [Chatbots](../plataforma/Chatbots/) repetem o nicho e o identificador do site. O código compartilhável fica na pasta da empresa. Insumos, margens, arquivos Excel gerados e dados de atendimento ficam em sua subpasta local `privado/`. Configure as credenciais de integrações no ambiente de execução.

Para trabalhar no exemplo de precificação, siga as [instruções da Mesa de Amora](../plataforma/Planilhas/confeitarias/mesa-de-amora/README.md). Publicar a vitrine, gerar uma planilha e ativar um chatbot são operações independentes.
