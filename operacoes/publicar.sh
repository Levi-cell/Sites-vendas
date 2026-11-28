#!/usr/bin/env bash
# Executado pelo PowerShell a partir do pacote confirmado no GitHub.
set -euo pipefail
umask 077
base=/srv/vitrines-django
fontes=$base/fontes
commit=${1:?Informe o commit}
digest=${2:?Informe o SHA-256 do pacote}
arquivo=${3:?Informe o arquivo recebido}
[[ $EUID == 0 && $commit =~ ^[0-9a-f]{40}$ && $digest =~ ^[0-9a-f]{64}$ ]]
[[ $arquivo =~ ^/tmp/vitrines-git-[0-9a-f]{32}/fonte\.tar\.gz$ && -f $arquivo && ! -L $arquivo ]]
[[ $(realpath -- "$base") == "$base" && -f "$base/.plataforma-vitrines" ]]
[[ ! -L $fontes ]]
exec 8>"$base/.fontes.lock"
flock -x 8
install -d -m 700 "$fontes"
temporario=$(mktemp -d "$fontes/.recebimento-XXXXXXXX")
trap 'rm -rf -- "$temporario"' EXIT
cp -- "$arquivo" "$temporario/fonte.tar.gz"
cd "$temporario"
printf '%s  %s\n' "$digest" fonte.tar.gz | sha256sum --check --status
mkdir repositorio

# O git archive grava o SHA no cabeçalho PAX global. A árvore publicada aceita
# somente arquivos e diretórios do projeto, inclusive suas permissões do Git.
python3 - "$commit" <<'PY'
import sys
import tarfile
from pathlib import PurePosixPath

reservados = {".git", ".idea", ".local", ".venv", "venv", "__pycache__", "privado", "node_modules"}
with tarfile.open("fonte.tar.gz", "r:gz") as pacote:
    if pacote.pax_headers.get("comment") != sys.argv[1]:
        raise SystemExit("O commit gravado no pacote diverge do commit confirmado.")
    for item in pacote.getmembers():
        caminho = PurePosixPath(item.name)
        if (not caminho.parts or caminho.is_absolute() or ".." in caminho.parts
                or reservados.intersection(caminho.parts)
                or not (item.isfile() or item.isdir())):
            raise SystemExit(f"Entrada inesperada no pacote: {item.name!r}")
PY
tar -xzf fonte.tar.gz --no-same-owner -C repositorio
test -f repositorio/plataforma/deploy/preparar.sh
test -f repositorio/plataforma/deploy/ativar.sh
origem="$fontes/$commit"
if [[ -e $origem || -L $origem ]]; then
    [[ -d $origem && ! -L $origem ]]
    diff -qr --no-dereference -- repositorio "$origem"
else
    mv -T -- repositorio "$origem"
fi
printf '%s\n' "$digest" > pacote.sha256
mv -fT -- pacote.sha256 "$fontes/$commit.sha256"
bash "$origem/plataforma/deploy/preparar.sh" "$commit"
bash "$origem/plataforma/deploy/ativar.sh" "$commit"
echo "Commit publicado: $commit"
