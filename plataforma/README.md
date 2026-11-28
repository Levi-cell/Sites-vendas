# Plataforma de vitrines Django

Uma aplicação Django serve sites de diferentes nichos. Cada domínio é associado explicitamente a um único site. O primeiro é [Fio de Sol](https://fiodesol.3esltech.com/). A página pública, as fotos e o fluxo do WhatsApp reproduzem a demonstração aprovada.

## Organização

| Diretório ou arquivo | Responsabilidade |
|---|---|
| `config/` | Configurações da aplicação, URL principal e ponto de entrada WSGI. |
| `vitrines/` | Lê os cadastros, valida configurações e escolhe o conteúdo pelo domínio da requisição. Inclui testes de isolamento entre marcas. |
| `sites/saloes/fiodesol/site.json` | Domínio, marca, textos, serviços, telefone de atendimento, referências e escolha do template. |
| `sites/saloes/fiodesol/static/fiodesol/` | Fotos e símbolo exclusivos do Fio de Sol. O nome da marca no caminho evita colisões com outros salões. |
| `templates/saloes/inicio.html` | Estrutura da página de salão: cabeçalho, apresentação, serviços, galeria e consulta. |
| `static/saloes/` | CSS responsivo e JavaScript da consulta, compartilhados entre os clientes que escolhem essa apresentação. |
| `sites/confeitarias/mesa-de-amora/` | Cadastro e acervo da confeitaria demonstrativa Mesa de Amora. |
| `Planilhas/<nicho>/<marca>/` | Código que gera as planilhas de cada empresa. O [gerador de precificação da Mesa de Amora](Planilhas/confeitarias/mesa-de-amora/) é o primeiro exemplo. |
| `Chatbots/<nicho>/<marca>/` | Código do atendimento automatizado de cada empresa, conforme o fluxo e o canal contratados. |
| `templates/confeitarias/` e `static/confeitarias/` | Catálogo de bolos, seleção de tamanho e data, consulta pelo WhatsApp e PDF de receitas. |
| `deploy/` | Preparação e ativação da aplicação, serviço do sistema e configuração do Nginx. |

O cadastro é carregado ao iniciar o processo. Os sites novos ficam em `sites/<nicho>/<marca>/`. Cadastros planos de instalações anteriores continuam reconhecidos. As marcas usam slugs e domínios únicos em toda a plataforma. Domínios não cadastrados recebem erro, sem cair no primeiro salão da lista. O conteúdo público vem de arquivos versionáveis. Este primeiro produto dispensa banco de dados. O número do WhatsApp do Fio de Sol está em branco por ser uma demonstração. O visitante pode escolher um destinatário ao compartilhar.

### Trabalhar nas extensões de uma empresa

Use o mesmo nicho e o mesmo identificador do site nas três árvores. Por exemplo, `sites/confeitarias/mesa-de-amora/`, `Planilhas/confeitarias/mesa-de-amora/` e `Chatbots/confeitarias/mesa-de-amora/` pertencem à mesma marca. Em salões, use `saloes/fiodesol/`. Ao cadastrar outra empresa, repita esse padrão com o identificador dela.

O código compartilhável e exemplos fictícios ficam na pasta da extensão. Dentro dela, `privado/` guarda insumos, margens, arquivos Excel gerados, conversas e dados da empresa apenas no computador de trabalho. Credenciais de integrações ficam no ambiente de execução. As pastas de extensões acompanham a revisão no GitHub e na VM, fora das rotas e dos arquivos estáticos do site. A geração de uma planilha e a ativação de um bot são operações independentes da publicação das vitrines.

## Executar no PyCharm ou no PowerShell

Use o interpretador do projeto, `C:\vendedor\venv\Scripts\python.exe`. O botão **Run** em `C:\vendedor\Venda de sites\main.py` inicia o servidor local em <http://127.0.0.1:8000/>. No PowerShell, estes comandos instalam as dependências, verificam a aplicação e iniciam o servidor.

```powershell
Set-Location 'C:\vendedor\Venda de sites\plataforma'
& 'C:\vendedor\venv\Scripts\python.exe' -m pip install -r requirements.txt
$env:DJANGO_DEBUG = '1'
$env:DJANGO_DEV_SITE = 'fiodesol'
& 'C:\vendedor\venv\Scripts\python.exe' manage.py check
& 'C:\vendedor\venv\Scripts\python.exe' manage.py test
& 'C:\vendedor\venv\Scripts\python.exe' manage.py runserver 127.0.0.1:8000
```

## Testar a confeitaria

No PowerShell, defina `$env:DJANGO_DEV_SITE = 'mesa-de-amora'` e execute `main.py` com o mesmo interpretador. O endereço local é <http://127.0.0.1:8000/>. O registro `mesa-de-amora.example` identifica a marca nos testes e na VM. O domínio público da confeitaria será configurado quando houver um endereço escolhido para ela. O formulário prepara a consulta e permite escolher o destinatário do WhatsApp. A planilha de custos é entregue privadamente à confeitaria.

A fotografia do bolo é de [David Holifield no Unsplash](https://unsplash.com/photos/round-chocolate-cake-Yvy24yYCY0o), sob a [licença Unsplash](https://unsplash.com/license). O PDF demonstrativo reúne três receitas autorais.

## Adicionar outro salão

1. Copie `sites/saloes/fiodesol` para `sites/saloes/<slug>`. Use identificador minúsculo com letras, números ou hífens. Renomeie também a subpasta de imagens de `static/fiodesol` para `static/<slug>`.
2. Edite o novo `site.json`: atualize `slug`, `domains`, nome, identidade, textos e URLs de imagens (ex.: `novo-salao/modelos.webp`). Use imagens autorizadas. O campo `whatsapp` recebe o número internacional do salão, apenas com dígitos. Para testar a versão demonstrativa, deixe-o vazio.
3. Mantenha `"template": "saloes/inicio.html"` para usar esse visual. Para pequenas diferenças de estilo, o template aceita `brand.stylesheet`, apontando para um CSS do cliente, dentro do próprio namespace. Para outro tipo de página, crie um template específico. O roteamento continua comum.
4. Abra o servidor local com `DJANGO_DEV_SITE` igual ao novo slug. Rode os testes, confira as fotos e o destino do botão. Revise o texto de demonstração, as políticas de indexação e os dados de atendimento antes de publicar um cliente real.
5. Configure o DNS e o certificado **apenas do novo domínio** e adicione um bloco HTTPS próprio no Nginx com `server_name` explícito e o `include` de `deploy/nginx/vitrine-locations.conf`. A localização ACME, os caminhos de certificado e a política de indexação são específicos de cada endereço. O mesmo processo Django atende os domínios cadastrados. O cadastro por si só não compra domínio nem cria registro DNS.

## Publicação e retorno de versão

Depois dos testes, envie o commit para a `main` do repositório. Execute na raiz da cópia local o [script de publicação](../operacoes/publicar.ps1). Use uma sessão temporária do transporte local ou um destino configurado no OpenSSH com autenticação e chave do servidor verificadas. O exemplo usa um alias SSH do operador.

```powershell
Set-Location 'C:\vendedor\Venda de sites'
.\operacoes\publicar.ps1 -DestinoSSH meu-alias
```

O script confirma o commit com o GitHub. A VM mantém uma cópia do conteúdo versionado em `/srv/vitrines-django/fontes/<SHA>`, fora da raiz pública do Nginx. A preparação instala um ambiente Python em `/srv/vitrines-django/releases/<id>`, valida os cadastros, executa os testes, coleta os arquivos estáticos e confere o Gunicorn. A ativação verifica o Django em loopback e depois o HTML e o CSS pelo HTTPS do Fio de Sol. Um erro na troca aciona a reversão para a versão anterior.

Para reativar uma versão preparada, execute `./operacoes/publicar.ps1 -DestinoSSH meu-alias -Reverter <id>`, usando o nome do diretório da versão. A configuração estática anterior está em `deploy/nginx/fiodesol-estatico.conf`. O diretório do desafio de renovação TLS continua em `/srv/fiodesol-catalogo`.

O serviço `vitrines-django` inicia com o sistema, usa uma identidade de execução própria e escuta somente em `127.0.0.1:18731`. Começa com um worker de duas threads e teto de memória de 256 MiB. O Nginx entrega os arquivos estáticos diretamente. A chave Django é gerada na VM e fica em `/etc/vitrines-django/ambiente` com acesso de root. A aplicação e o chatbot têm processos e diretórios separados.
