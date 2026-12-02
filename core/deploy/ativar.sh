#!/usr/bin/env bash
# Aceita tanto uma nova versão preparada quanto uma versão anterior para reversão.
set -euo pipefail
umask 022
base=/srv/vitrines-django
id=${1:?Informe a versão preparada}
[[ $EUID == 0 && $id =~ ^[A-Za-z0-9][A-Za-z0-9_-]{0,60}$ ]]
dest="$base/releases/$id"
test -f "$dest/.pronto"
exec 9>"$base/.publicacao.lock"
flock -x 9
unit=/etc/systemd/system/vitrines-django.service
previous=$(readlink -f "$base/atual" || true)
[[ -L "$base/atual" ]] || previous=
if [[ -n $previous ]]; then
    [[ $previous == "$base/releases/"* && -f $previous/.pronto ]]
    cmp -s "$unit" "$previous/deploy/systemd/vitrines-django.service"
else
    test ! -e "$unit"
    test -z "$(ss -H -ltn 'sport = :18731')"
fi
hosts=$(cd "$dest" && DJANGO_DEBUG=1 DJANGO_DEV_SITE= .venv/bin/python -c 'import os; os.environ["DJANGO_SETTINGS_MODULE"]="config.settings"; from django.conf import settings; print("\n".join(settings.VITRINES.por_dominio))')
if [[ -z $hosts ]]; then echo "Cadastre um site antes de ativar a plataforma." >&2; exit 1; fi
nginx -t
swap_release() {
    ln -sfn "$1" "$base/.atual-novo"
    mv -Tf "$base/.atual-novo" "$base/atual"
}
restore() {
    set +e
    if [[ -n $previous ]]; then
        swap_release "$previous"
        install -m 644 "$previous/deploy/systemd/vitrines-django.service" "$unit"
        systemctl daemon-reload && systemctl restart vitrines-django
    else
        systemctl disable --now vitrines-django
        rm -f "$unit" "$base/atual"
        systemctl daemon-reload
    fi
    nginx -t && systemctl reload nginx
    echo "Falha ao ativar $id; reversão executada." >&2
}
on_error() { rc=$?; trap - ERR; restore; exit "$rc"; }
trap on_error ERR
swap_release "$dest"
install -m 644 "$dest/deploy/systemd/vitrines-django.service" "$unit"
systemctl daemon-reload
systemctl enable vitrines-django
systemctl restart vitrines-django
while IFS= read -r host; do
    curl --retry 12 --retry-delay 1 --retry-connrefused --max-time 4 -fsS \
        -H "Host: $host" -H 'X-Forwarded-Proto: https' http://127.0.0.1:18731/ -o /dev/null
done <<< "$hosts"
nginx -t && systemctl reload nginx
echo "Versão ativa: $id"
