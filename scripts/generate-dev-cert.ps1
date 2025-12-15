Param(
  [string]$Domain = "branchloans.com"
)

$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$certDir = Join-Path $repoRoot "certs"
New-Item -ItemType Directory -Force -Path $certDir | Out-Null

$keyPath = Join-Path $certDir "$Domain.key"
$crtPath = Join-Path $certDir "$Domain.crt"

if (-not (Get-Command openssl -ErrorAction SilentlyContinue)) {
  Write-Error "OpenSSL not found in PATH. Install OpenSSL or run this script from WSL."
}

# Generate a local self-signed cert with Subject Alternative Names.
$opensslCfg = @"
[req]
default_bits       = 2048
distinguished_name = req_distinguished_name
req_extensions     = req_ext
prompt             = no

[req_distinguished_name]
CN = $Domain

[req_ext]
subjectAltName = @alt_names

[alt_names]
DNS.1 = $Domain
DNS.2 = localhost
IP.1  = 127.0.0.1
"@

$tmpCfg = New-TemporaryFile
try {
  Set-Content -Path $tmpCfg -Value $opensslCfg -Encoding ascii

  & openssl req -x509 -nodes -days 365 -newkey rsa:2048 `
    -keyout "$keyPath" `
    -out "$crtPath" `
    -config "$tmpCfg" `
    -extensions req_ext | Out-Null
}
finally {
  Remove-Item -Force $tmpCfg -ErrorAction SilentlyContinue
}

Write-Host "Generated:" 
Write-Host "  $keyPath"
Write-Host "  $crtPath"
Write-Host "Note: This is a self-signed cert; browsers will warn you." 

if ($IsWindows) {
  # nginxinc/nginx-unprivileged runs as a non-root user; ensure bind-mounted files are readable.
  & icacls "$certDir" /grant "Users:(OI)(CI)(RX)" | Out-Null
  & icacls "$keyPath" /grant "Users:(R)" | Out-Null
  & icacls "$crtPath" /grant "Users:(R)" | Out-Null
}
