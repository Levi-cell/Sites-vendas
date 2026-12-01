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
vhost=/etc/nginx/sites-available/zz-fiodesol-catalogo
test "$(readlink -f /etc/nginx/sites-enabled/zz-fiodesol-catalogo)" = "$vhost"
previous=$(readlink -f "$base/atual" || true)
[[ -L "$base/atual" ]] || previous=
if [[ -n $previous ]]; then
    [[ $previous == "$base/releases/"* && -f $previous/.pronto ]]
    cmp -s "$unit" "$previous/deploy/systemd/vitrines-django.service"
    cmp -s "$vhost" "$previous/deploy/nginx/fiodesol.conf"
else
    test ! -e "$unit"
    test -z "$(ss -H -ltn 'sport = :18731')"
    cmp -s "$vhost" "$dest/deploy/nginx/fiodesol-estatico.conf"
fi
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
        install -m 644 "$previous/deploy/nginx/fiodesol.conf" "$vhost"
        systemctl daemon-reload && systemctl restart vitrines-django
    else
        install -m 644 "$dest/deploy/nginx/fiodesol-estatico.conf" "$vhost"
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
host=fiodesol.3esltech.com
curl --retry 12 --retry-delay 1 --retry-connrefused --max-time 3 -fsS \
    -H "Host: $host" -H 'X-Forwarded-Proto: https' http://127.0.0.1:18731/ -o /dev/null
test "$(curl -s -o /dev/null -w '%{http_code}' -H 'Host: sem-site.invalid' -H 'X-Forwarded-Proto: https' http://127.0.0.1:18731/)" = 400
install -m 644 "$dest/deploy/nginx/fiodesol.conf" "$vhost.novo"
mv -f "$vhost.novo" "$vhost"
nginx -t
systemctl reload nginx
# Versões anteriores à separação por marca publicavam o tema na pasta do nicho.
tema=saloes
if [[ -f "$dest/var/static/saloes/fiodesol/inicio.css" ]]; then
    tema=saloes/fiodesol
fi
css="/static/$tema/inicio.css"
js="/static/$tema/inicio.js"
opcoes_curl=(-fsS --max-time 4 --resolve "$host:443:127.0.0.1")
# Verifica se o HTML ativo referencia os dois recursos servidos pelo Nginx.
for i in {1..10}; do
    if pagina=$(curl "${opcoes_curl[@]}" "https://$host/") &&
       grep -Fq "href=\"$css\"" <<< "$pagina" &&
       grep -Fq "src=\"$js\"" <<< "$pagina" &&
       curl "${opcoes_curl[@]}" "https://$host$css" -o /dev/null &&
       curl "${opcoes_curl[@]}" "https://$host$js" -o /dev/null; then
        echo "Versão ativa: $id"; exit 0
    fi
    sleep 1
done
false
