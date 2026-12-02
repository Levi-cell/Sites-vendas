# Desenvolver e testar um site

## Abrir no computador

No PyCharm, abra `C:\vendedor\Venda de sites`, selecione o interpretador `C:\vendedor\venv\Scripts\python.exe` e execute [main.py](../main.py). Para visualizar uma marca cadastrada em localhost, defina `DJANGO_DEV_SITE` com o identificador dela.

No PowerShell, os comandos abaixo instalam as dependências, conferem a configuração do Django, rodam os testes e iniciam a vitrine escolhida.

```powershell
Set-Location 'C:\vendedor\Venda de sites\plataforma'
& 'C:\vendedor\venv\Scripts\python.exe' -m pip install -r requirements.txt
$env:DJANGO_DEBUG = '1'
# Para visualizar uma marca cadastrada: $env:DJANGO_DEV_SITE = 'nome-da-marca'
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

Cada domínio identifica uma única marca. Os sites são carregados a partir dos arquivos versionados e podem funcionar sem banco de dados. Cadastros do formato plano anterior também são reconhecidos.

## Criar o cadastro de outra empresa

1. Crie a pasta da empresa em `core/sites/marcas/<nicho>/<marca>/` com um arquivo `site.json`. Use um identificador único em minúsculas, com letras, números ou hífens. Atualize `slug`, `domains`, textos e o número de WhatsApp no formato internacional com dígitos.
2. Crie `midias/sites/<nicho>/<marca>/` e coloque ali os arquivos autorizados. No cadastro, use referências como `novo-salao/modelos.webp`. A URL pública será `/static/novo-salao/modelos.webp`.
3. Selecione o template do nicho, por exemplo `saloes/inicio.html`. O salão aceita CSS específico com `brand.stylesheet` apontando para um arquivo no espaço da marca. A organização anterior em `plataforma/sites/<nicho>/<marca>/static/<marca>/` continua disponível para os cadastros que a utilizam.
4. Teste a vitrine com `DJANGO_DEV_SITE` igual ao identificador. Confira fotos, contatos e navegação em telas de tamanhos diferentes. Para publicar um domínio novo, veja o [guia de publicação](publicacao.md).

## Planilhas e chatbots

[Planilhas](../plataforma/Planilhas/) e [Chatbots](../plataforma/Chatbots/) repetem o nicho e o identificador do site. O código compartilhável fica na pasta da empresa. Insumos, margens, arquivos Excel gerados e dados de atendimento ficam em sua subpasta local `privado/`. Configure as credenciais de integrações no ambiente de execução.

Para trabalhar no exemplo de precificação, siga as [instruções da Mesa de Amora](../plataforma/Planilhas/confeitarias/mesa-de-amora/README.md). Publicar a vitrine, gerar uma planilha e ativar um chatbot são operações independentes.
