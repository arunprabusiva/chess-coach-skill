#!/bin/bash
# Prepares a server that already runs nginx and certbot to serve the GrandMind
# website as its own HTTPS site beside whatever is there. Run it once, as root:
#
#   sudo bash setup.sh <commit>     # needs the DNS record to exist first
#   sudo bash setup.sh --remove     # takes the site off again
#
# It adds its own files only and never edits another site's configuration. If
# nginx rejects the result, the previous GrandMind configuration is put back.
# Safe to run again. Later versions arrive through GitHub Actions; see README.md.
set -euo pipefail

domain=grandmind.sharpzeal.com
home=/var/www/grandmind
acme_root=/var/www/acme        # already served by the site on port 80
conf=/etc/nginx/conf.d/grandmind.conf
updater=/usr/local/sbin/grandmind-site-update

[[ $EUID -eq 0 ]] || { echo "run this as root (sudo)"; exit 1; }

if [[ "${1:-}" == --remove ]]; then
  rm -f "$conf" "$updater"
  nginx -t -q && systemctl reload nginx
  echo "removed; the files in $home and the certificate are still there"
  exit 0
fi

commit="${1:-}"
[[ "$commit" =~ ^[0-9a-f]{40}$ ]] || { echo "usage: setup.sh <full commit> | --remove"; exit 2; }
for tool in nginx certbot curl tar; do
  command -v "$tool" >/dev/null || { echo "$tool is not installed"; exit 1; }
done
nginx -t -q || { echo "nginx is already misconfigured; fix that first"; exit 1; }

echo "1/3 fetching the website"
id grandmind-site >/dev/null 2>&1 || useradd --system --home-dir "$home" --shell /sbin/nologin grandmind-site
install -d -m 755 -o grandmind-site -g grandmind-site "$home" "$home/releases"
cat > "$updater" <<'SCRIPT'
#!/bin/bash
# Installs one commit of the website. Written by GrandMind's server/setup.sh;
# runs as the grandmind-site user, which can write only to its own folder.
set -euo pipefail
umask 022
commit="${1:-}"
[[ "$commit" =~ ^[0-9a-f]{40}$ ]] || { echo "not a full commit"; exit 2; }
home=/var/www/grandmind
cd "$home"   # the caller's folder may not be readable by this user
exec 9> "$home/.lock"; flock -w 120 9
work=$(mktemp -d "$home/.work.XXXXXX")
trap 'rm -rf "$work"' EXIT
curl -fsSL --retry 3 --max-time 120 --max-filesize 100000000 -o "$work/site.tar.gz" \
  "https://codeload.github.com/arunprabusiva/grandmind/tar.gz/$commit"
tar -xzf "$work/site.tar.gz" -C "$work" --strip-components=1 --no-same-owner --wildcards '*/site/*'
# Plain files only: a link could point outside the website's folder.
find "$work/site" -type l -delete
for page in index.html style.css board.js puzzle.js; do
  [[ -s "$work/site/$page" ]] || { echo "$page is missing; keeping the current version"; exit 1; }
done
echo "$commit" > "$work/site/release.txt"
release="$home/releases/$(date -u +%Y%m%dT%H%M%SZ)-${commit:0:12}"
rm -rf "$release"
mv "$work/site" "$release"
chmod -R u=rwX,go=rX "$release"
ln -sfn "$release" "$home/next" && mv -Tf "$home/next" "$home/current"
ls -1d "$home"/releases/*/ | sort -r | tail -n +6 | xargs -r rm -rf
echo "now serving $commit"
SCRIPT
chmod 755 "$updater"
runuser -u grandmind-site -- "$updater" "$commit"

echo "2/3 HTTPS certificate"
install -d -m 755 "$acme_root"
if [[ ! -s "/etc/letsencrypt/live/$domain/fullchain.pem" ]]; then
  certbot certonly --webroot -w "$acme_root" -d "$domain" --non-interactive --agree-tos \
    --register-unsafely-without-email --keep-until-expiring \
    || { echo "No certificate. Check that $domain points at this server, then run this again. Nothing else changed."; exit 1; }
fi
# Renewal: certbot's own timer, then nginx picks up the new certificate.
hook=/etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh
if [[ ! -e "$hook" ]]; then
  install -d -m 755 "$(dirname "$hook")"
  printf '#!/bin/sh\nsystemctl reload nginx\n' > "$hook"; chmod 755 "$hook"
fi
systemctl enable --now certbot-renew.timer >/dev/null 2>&1 || echo "WARNING: certbot-renew.timer not found"

echo "3/3 nginx"
backup=""; if [[ -f "$conf" ]]; then backup=$(mktemp); cp -a "$conf" "$backup"; fi
cat > "$conf" <<NGINX
# Written by GrandMind's server/setup.sh.
server {
    listen 80;
    server_name $domain;
    location /.well-known/acme-challenge/ { root $acme_root; }
    location / { return 301 https://$domain\$request_uri; }
}
server {
    listen 443 ssl;
    server_name $domain;
    ssl_certificate /etc/letsencrypt/live/$domain/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/$domain/privkey.pem;
    root $home/current;
    index index.html;
    access_log off;
    server_tokens off;
    gzip on;
    gzip_vary on;
    gzip_types text/css application/javascript text/javascript image/svg+xml application/xml text/plain;
    add_header Cache-Control "no-cache" always;
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    add_header Content-Security-Policy "default-src 'none'; img-src 'self'; media-src 'self'; font-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'" always;
    location / { try_files \$uri \$uri/ =404; }
}
NGINX
if ! nginx -t -q; then
  if [[ -n "$backup" ]]; then cp -a "$backup" "$conf"; else rm -f "$conf"; fi
  echo "nginx rejected the configuration; put it back as it was"; exit 1
fi
rm -f "$backup"
systemctl reload nginx

# The reload is asynchronous: old workers can answer for a moment.
for attempt in $(seq 1 15); do
  if curl -fsS -o /dev/null --resolve "$domain:443:127.0.0.1" "https://$domain/" 2>/dev/null; then
    echo "done: https://$domain is live"
    exit 0
  fi
  sleep 1
done
echo "nginx is configured, but https://$domain did not answer correctly on this server"
exit 1
