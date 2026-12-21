#!/bin/bash
# Build 3-level chains (root -> intermediate -> leaf) for each signature algorithm.
set -e
: "${OSSL:?set OSSL to an OpenSSL >= 3.5 prefix}"
export LD_LIBRARY_PATH="$OSSL/lib:$OSSL/lib64:${LD_LIBRARY_PATH:-}"
O="$OSSL/bin/openssl"
CERTS="${CERTS:-$(dirname "$0")/certs}"; mkdir -p "$CERTS"; cd "$CERTS"
gen() { # name, genpkey args
  case $1 in
    rsa)   echo "-algorithm RSA -pkeyopt rsa_keygen_bits:2048";;
    ecdsa) echo "-algorithm EC -pkeyopt ec_paramgen_curve:P-256";;
    mldsa44) echo "-algorithm ML-DSA-44";;
    mldsa65) echo "-algorithm ML-DSA-65";;
    mldsa87) echo "-algorithm ML-DSA-87";;
  esac
}
for a in rsa ecdsa mldsa44 mldsa65 mldsa87; do
  for r in root int leaf; do $O genpkey $(gen $a) -out $a-$r.key 2>/dev/null; done
  $O req -x509 -new -key $a-root.key -subj "/CN=Bench Root $a" -days 365 -out $a-root.crt \
     -addext basicConstraints=critical,CA:TRUE -addext keyUsage=critical,keyCertSign
  $O req -new -key $a-int.key -subj "/CN=Bench Int $a" -out $a-int.csr
  printf "basicConstraints=critical,CA:TRUE,pathlen:0\nkeyUsage=critical,keyCertSign\n" > ext-int
  $O x509 -req -in $a-int.csr -CA $a-root.crt -CAkey $a-root.key -days 365 -out $a-int.crt -extfile ext-int 2>/dev/null
  $O req -new -key $a-leaf.key -subj "/CN=localhost" -out $a-leaf.csr
  printf "subjectAltName=DNS:localhost,IP:127.0.0.1\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\n" > ext-leaf
  $O x509 -req -in $a-leaf.csr -CA $a-int.crt -CAkey $a-int.key -days 365 -out $a-leaf.crt -extfile ext-leaf 2>/dev/null
  cat $a-leaf.crt $a-int.crt > $a-chain.crt
  echo "$a: leaf=$($O x509 -in $a-leaf.crt -outform DER | wc -c)B int=$($O x509 -in $a-int.crt -outform DER | wc -c)B"
done
