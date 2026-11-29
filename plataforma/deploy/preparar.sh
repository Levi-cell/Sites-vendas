#!/usr/bin/env bash
# Prepara uma versão sem alterar o site que está atendendo.
set -euo pipefail
umask 022
base=/srv/vitrines-django
src=$(cd "$(dirname "$0")/.." && pwd -P)
id=${1:?Informe o identificador da versão}
[[ $EUID == 0 && $id =~ ^[A-Za-z0-9][A-Za-z0-9_-]{0,60}$ ]]
if [[ -e $base ]]; then test -f "$base/.plataforma-vitrines"; fi
install -d -m 755 "$base/releases"
touch "$base/.plataforma-vitrines"
exec 9>"$base/.publicacao.lock"
flock -x 9
dest="$base/releases/$id"
[[ ! -L $dest ]]
if [[ -d $dest && -f $dest/.pronto ]]; then
    echo "Versão já preparada: $id"
    exit 0
fi
if [[ -e $dest ]]; then
    # O venv contém caminhos absolutos. Reserve o destino final para a nova
    # tentativa e preserve a preparação incompleta para inspeção.
    [[ -d $dest && $(readlink -f "$base/atual" || true) != "$dest" ]]
    falha=$(mktemp -d "$base/releases/.incompleta-${id}-XXXXXXXX")
    mv -T -- "$dest" "$falha/release"
    echo "Preparação incompleta preservada em $falha/release" >&2
fi
install -d -m 755 "$dest"
cp -R "$src"/{config,vitrines,sites,Planilhas,Chatbots,templates,static,deploy,requirements.txt,manage.py,README.md} "$dest/"
install -d -m 755 "$dest/midias"
cp -R "$src/../midias/sites" "$dest/midias/"
envfile=/etc/vitrines-django/ambiente
install -d -m 700 /etc/vitrines-django
if [[ ! -f "$envfile" ]]; then
    (umask 077; printf 'DJANGO_SECRET_KEY=%s\n' "$(openssl rand -hex 48)" > "$envfile.tmp")
    mv "$envfile.tmp" "$envfile"
fi
set -a
. "$envfile"
set +a
export DJANGO_DEBUG=0 PYTHONDONTWRITEBYTECODE=1
cd "$dest"
python3 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check --only-binary=:all: -r requirements.txt
.venv/bin/python manage.py check
.venv/bin/python manage.py test --noinput
.venv/bin/python manage.py collectstatic --noinput
.venv/bin/gunicorn --check-config config.wsgi:application
touch "$dest/.pronto"
echo "Versão preparada: $id"
