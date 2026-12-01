#!/usr/bin/env bash
# Executar na VM após publicar a revisão e apontar o registro A para a Lightsail.
set -euo pipefail
test "$EUID" = 0
base=/srv/vitrines-django
marca=${1:?Informe o subdomínio da prévia}
case "$marca" in
    nedsonstudio|fabianachaves|emersonestofados|bellocorte) ;;
    *) echo "Prévia desconhecida." >&2; exit 1 ;;
esac
host="$marca.3esltech.com"
webroot="$base/acme/$marca"
arquivo="/etc/nginx/sites-available/$host"
ativo="/etc/nginx/sites-enabled/$host"
fonte="$base/atual/deploy/nginx/$marca.conf"
test -f "$fonte"
exec 9>"$base/.$marca.lock"
flock -x 9
tmp=$(mktemp -d)
trap 'rm -f "$tmp/http.conf"; rmdir "$tmp"' EXIT
# Deriva do mesmo arquivo apenas o primeiro servidor, que atende o desafio HTTP.
sed -n '1,/^}$/p' "$fonte" > "$tmp/http.conf"
if [[ -e "$arquivo" || -L "$arquivo" ]]; then
    test -f "$arquivo" && test ! -L "$arquivo"
    cmp -s "$arquivo" "$fonte" || cmp -s "$arquivo" "$tmp/http.conf"
fi
if [[ -e "$ativo" || -L "$ativo" ]]; then
    test "$(readlink "$ativo")" = "$arquivo"
fi
install -d -m 755 "$webroot/.well-known/acme-challenge"
if [[ ! -e "$arquivo" ]]; then install -m 644 "$tmp/http.conf" "$arquivo"; fi
if [[ ! -L "$ativo" ]]; then ln -s "$arquivo" "$ativo"; fi
nginx -t && systemctl reload nginx
certbot certonly --quiet --non-interactive --webroot -w "$webroot" \
    --cert-name "$host" -d "$host" --keep-until-expiring
install -m 644 "$fonte" "$arquivo"
if ! nginx -t; then
    install -m 644 "$tmp/http.conf" "$arquivo"
    exit 1
fi
systemctl reload nginx
curl --retry 5 --retry-all-errors --max-time 8 -fsS \
    --resolve "$host:443:127.0.0.1" "https://$host/" -o /dev/null
