#!/bin/bash


#we can run this to generate the self signed certs.
SSL_DIR="./ssl"
mkdir -p "$SSL_DIR"

openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout "$SSL_DIR/key.pem" \
    -out "$SSL_DIR/cert.pem" \
    -subj "/C=US/ST=State/L=City/O=Organization/CN=branchloans.com" \
    -addext "subjectAltName=DNS:branchloans.com,DNS:www.branchloans.com,DNS:localhost,IP:127.0.0.1"

echo "SSL certificates generated in $SSL_DIR/"
echo "Certificate: $SSL_DIR/cert.pem"
echo "Private Key: $SSL_DIR/key.pem"

