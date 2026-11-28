[CmdletBinding(DefaultParameterSetName = 'Publicar')]
param(
    [Parameter(ParameterSetName = 'Publicar')]
    [ValidatePattern('^[A-Za-z0-9][A-Za-z0-9._/-]*$')]
    [string] $Ramo = 'main',

    [Parameter(Mandatory, ParameterSetName = 'Reverter')]
    [ValidatePattern('^[A-Za-z0-9][A-Za-z0-9_-]{0,60}$')]
    [string] $Reverter,

    [ValidatePattern('^[A-Za-z0-9][A-Za-z0-9_.@-]*$')]
    [string] $DestinoSSH
)

$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
$cliente = Join-Path $raiz '.local/trabalho/transporte/cliente.ps1'
$opcoesSSH = @('-o', 'StrictHostKeyChecking=yes', '-o', 'BatchMode=yes',
    '-o', 'ForwardAgent=no', '-o', 'ClearAllForwardings=yes', '-o', 'ConnectTimeout=15')

function Invoke-Git {
    & git -C $raiz @args
    if ($LASTEXITCODE -ne 0) { throw "Falha no Git ($($args[0]))." }
}

function Invoke-NaVM([string] $Comando) {
    if ($DestinoSSH) {
        & ssh.exe @opcoesSSH -T $DestinoSSH $Comando
    } else {
        & $cliente -Comando $Comando
    }
    if ($LASTEXITCODE -ne 0) { throw "Falha ao executar o comando na VM (codigo $LASTEXITCODE)." }
}

function Send-Arquivo([string] $Arquivo, [string] $Destino) {
    if ($DestinoSSH) {
        & scp.exe @opcoesSSH -- $Arquivo ("${DestinoSSH}:$Destino")
    } else {
        & $cliente -Arquivo $Arquivo -Destino $Destino
    }
    if ($LASTEXITCODE -ne 0) { throw "Falha ao transferir o arquivo (codigo $LASTEXITCODE)." }
}

if (-not $DestinoSSH -and -not (Test-Path -LiteralPath $cliente -PathType Leaf)) {
    throw 'Informe -DestinoSSH com um alias SSH configurado, ou configure o transporte Lightsail local.'
}

if ($PSCmdlet.ParameterSetName -eq 'Reverter') {
    Invoke-NaVM "sudo -n flock -x /srv/vitrines-django/.fontes.lock bash /srv/vitrines-django/atual/deploy/ativar.sh '$Reverter'"
    return
}

$pastaGit = (Resolve-Path -LiteralPath (Invoke-Git rev-parse --show-toplevel)).Path
if ($pastaGit -ne (Resolve-Path -LiteralPath $raiz).Path) { throw 'O repositorio precisa estar na raiz deste negocio.' }
$origin = Invoke-Git remote get-url origin
if ($origin -notmatch '^(https://github\.com/|git@github\.com:|ssh://git@github\.com/)Levi-cell/Sites-vendas(?:\.git)?/?$') {
    throw 'O origin precisa apontar para Levi-cell/Sites-vendas no GitHub.'
}
if (Invoke-Git status --porcelain --untracked-files=normal) { throw 'Revise e salve as mudancas locais no Git antes de publicar.' }

$ref = "refs/heads/$Ramo"
Invoke-Git check-ref-format $ref
Invoke-Git fetch --no-tags origin $ref
$commit = Invoke-Git rev-parse --verify 'FETCH_HEAD^{commit}'
$remoto = Invoke-Git ls-remote --exit-code origin $ref
if ($commit -cnotmatch '^[0-9a-f]{40}$' -or ($remoto -split "\s+")[0] -cne $commit -or (Invoke-Git rev-parse HEAD) -cne $commit) {
    throw 'O HEAD local e o commit atual do ramo remoto precisam coincidir. Confira o push antes de publicar.'
}

$nonce = [guid]::NewGuid().ToString('N')
$arquivo = Join-Path ([IO.Path]::GetTempPath()) "vitrines-$nonce.tar.gz"
$tempVM = "/tmp/vitrines-git-$nonce"
$criouPasta = $false
try {
    # O Git para Windows pode converter LF para CRLF ao exportar um commit.
    # A VM deve receber os mesmos bytes armazenados no repositório.
    Invoke-Git -c core.autocrlf=false -c core.eol=lf archive --format=tar.gz "--output=$arquivo" $commit
    $digest = (Get-FileHash -LiteralPath $arquivo -Algorithm SHA256).Hash.ToLowerInvariant()
    Invoke-NaVM "umask 077 && mkdir -- '$tempVM'"
    $criouPasta = $true
    Send-Arquivo $arquivo "$tempVM/fonte.tar.gz"
    # A sessao SSH autenticada entrega um unico pacote. O instalador vem do proprio commit.
    Invoke-NaVM "set -eu; cd '$tempVM'; printf '%s  %s\n' '$digest' fonte.tar.gz | sha256sum --check --status; tar -xOzf fonte.tar.gz operacoes/publicar.sh > publicar.sh; sudo -n bash ./publicar.sh '$commit' '$digest' '$tempVM/fonte.tar.gz'"
} finally {
    if ($criouPasta) {
        try { Invoke-NaVM "rm -f -- '$tempVM/fonte.tar.gz' '$tempVM/publicar.sh' && rmdir -- '$tempVM'" }
        catch { Write-Warning "Falha ao limpar a pasta temporaria da VM: $tempVM" }
    }
    if (Test-Path -LiteralPath $arquivo -PathType Leaf) { Remove-Item -LiteralPath $arquivo }
}
