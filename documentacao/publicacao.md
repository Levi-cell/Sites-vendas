# Publicar no GitHub e na VM

1. Implemente na raiz de `C:\vendedor\Venda de sites`. Teste a página localmente com o [guia de desenvolvimento](desenvolvimento.md). Revise o que entrou no commit com `git diff --cached`.
2. Envie o commit para a branch `main` de [Levi-cell/Sites-vendas](https://github.com/Levi-cell/Sites-vendas).
3. Execute na raiz o [script de publicação](../operacoes/publicar.ps1) com a sessão temporária da Lightsail aberta ou informe um destino SSH configurado. O script compara a revisão local com a que está no GitHub.

```powershell
Set-Location 'C:\vendedor\Venda de sites'
.\operacoes\publicar.ps1
```

Com um alias do OpenSSH, use `.\operacoes\publicar.ps1 -DestinoSSH meu-alias`. O SSH usa a autenticação configurada e verifica a chave do servidor.

## O que a publicação verifica

A VM guarda o conteúdo versionado em `/srv/vitrines-django/fontes/<SHA>`, fora da raiz do Nginx. A [preparação](../plataforma/deploy/preparar.sh) cria o ambiente Python em `/srv/vitrines-django/releases/<id>`, valida os cadastros, executa os testes, coleta os arquivos estáticos e confere o Gunicorn. A [ativação](../plataforma/deploy/ativar.sh) verifica o Django pela interface local e o Fio de Sol por HTTPS. Uma falha durante a troca aciona a reversão para a versão anterior.

Para reativar uma versão já preparada, execute `.\operacoes\publicar.ps1 -DestinoSSH meu-alias -Reverter <id>`. O identificador corresponde ao nome da pasta da versão. A [configuração estática anterior](../plataforma/deploy/nginx/fiodesol-estatico.conf) e o diretório do desafio de renovação TLS `/srv/fiodesol-catalogo` continuam disponíveis.

## Atender um novo domínio

Configure o DNS e o certificado do novo domínio. Crie um bloco HTTPS no Nginx com `server_name` explícito e o `include` de [vitrine-locations.conf](../plataforma/deploy/nginx/vitrine-locations.conf). O mesmo processo Django atende as marcas cadastradas. Os caminhos do certificado, do desafio ACME e a política de indexação pertencem ao domínio correspondente.

O serviço `vitrines-django` inicia com o sistema, usa uma identidade de execução própria e escuta em `127.0.0.1:18731`. Usa um worker de duas threads e teto de memória de 256 MiB. O Nginx entrega os arquivos estáticos. A chave Django é gerada na VM e fica em `/etc/vitrines-django/ambiente`, acessível a root. O chatbot existente usa outro processo e diretório.
