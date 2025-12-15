#!/usr/bin/env bash
set -euo pipefail

CERT_DIR="${1:-certs}"
DOMAIN="branchloans.com"
KEY_FILE="$CERT_DIR/$DOMAIN.key"
CRT_FILE="$CERT_DIR/$DOMAIN.crt"

mkdir -p "$CERT_DIR"

TMP_CONF="$(mktemp)"
trap 'rm -f "$TMP_CONF"' EXIT

cat > "$TMP_CONF" <<EOF
[req]
distinguished_name=req_distinguished_name
x509_extensions=v3_req
prompt=no

[req_distinguished_name]
CN=$DOMAIN

[v3_req]
subjectAltName=@alt_names
keyUsage=digitalSignature,keyEncipherment
extendedKeyUsage=serverAuth

[alt_names]
DNS.1=$DOMAIN
DNS.2=localhost
IP.1=127.0.0.1
EOF

openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
  -keyout "$KEY_FILE" \
  -out "$CRT_FILE" \
  -config "$TMP_CONF"

# nginxinc/nginx-unprivileged runs as a non-root user; ensure the mounted files are readable.
chmod 755 "$CERT_DIR"
chmod 644 "$CRT_FILE" "$KEY_FILE"

echo "Wrote: $KEY_FILE"
echo "Wrote: $CRT_FILE"
