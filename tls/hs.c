// In-memory TLS 1.3 full-handshake benchmark (OpenSSL 3.6). Times client and
// server CPU separately and counts bytes each side writes.
// usage: hs <certdir> <alg> <group> <iterations>
#include <openssl/ssl.h>
#include <openssl/err.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e6+t.tv_nsec/1e3;}
static void die(const char*m){fprintf(stderr,"%s\n",m);ERR_print_errors_fp(stderr);exit(1);}

// move pending bytes from one side's write BIO to the other side's read BIO
static size_t pump(BIO*from,BIO*to){char buf[65536];size_t tot=0;int n;
  while((n=BIO_read(from,buf,sizeof buf))>0){BIO_write(to,buf,n);tot+=n;}return tot;}

int main(int argc,char**argv){
  if(argc<5)die("usage");
  const char*d=argv[1],*a=argv[2],*g=argv[3];int N=atoi(argv[4]);char p[512];
  SSL_CTX*sc=SSL_CTX_new(TLS_server_method()),*cc=SSL_CTX_new(TLS_client_method());
  SSL_CTX_set_min_proto_version(sc,TLS1_3_VERSION);SSL_CTX_set_min_proto_version(cc,TLS1_3_VERSION);
  snprintf(p,sizeof p,"%s/%s-chain.crt",d,a);if(SSL_CTX_use_certificate_chain_file(sc,p)!=1)die("cert");
  snprintf(p,sizeof p,"%s/%s-leaf.key",d,a);if(SSL_CTX_use_PrivateKey_file(sc,p,SSL_FILETYPE_PEM)!=1)die("key");
  snprintf(p,sizeof p,"%s/%s-root.crt",d,a);if(SSL_CTX_load_verify_locations(cc,p,NULL)!=1)die("ca");
  SSL_CTX_set_verify(cc,SSL_VERIFY_PEER,NULL);
  if(SSL_CTX_set1_groups_list(sc,g)!=1||SSL_CTX_set1_groups_list(cc,g)!=1)die("groups");
  SSL_CTX_set_options(sc,SSL_OP_NO_TICKET);SSL_CTX_set_options(cc,SSL_OP_NO_TICKET);
  SSL_CTX_set_session_cache_mode(sc,SSL_SESS_CACHE_OFF);SSL_CTX_set_session_cache_mode(cc,SSL_SESS_CACHE_OFF);
  double tc=0,ts=0;size_t bc=0,bs=0;int flights=0;
  for(int i=-20;i<N;i++){ // 20 warm-up iterations
    SSL*c=SSL_new(cc),*s=SSL_new(sc);
    BIO*cr=BIO_new(BIO_s_mem()),*cw=BIO_new(BIO_s_mem()),*sr=BIO_new(BIO_s_mem()),*sw=BIO_new(BIO_s_mem());
    SSL_set_bio(c,cr,cw);SSL_set_bio(s,sr,sw);SSL_set_connect_state(c);SSL_set_accept_state(s);
    SSL_set_tlsext_host_name(c,"localhost");SSL_set1_host(c,"localhost");
    int cd=0,sd=0,fl=0;double t;
    while(!cd||!sd){
      t=now();int r=SSL_do_handshake(c);if(i>=0)tc+=now()-t;
      if(r==1)cd=1;else if(SSL_get_error(c,r)!=SSL_ERROR_WANT_READ)die("client hs");
      size_t n=pump(cw,sr);if(i>=0)bc+=n;if(n)fl++;
      t=now();r=SSL_do_handshake(s);if(i>=0)ts+=now()-t;
      if(r==1)sd=1;else if(SSL_get_error(s,r)!=SSL_ERROR_WANT_READ)die("server hs");
      n=pump(sw,cr);if(i>=0)bs+=n;if(n)fl++;
    }
    if(i==0){flights=fl;if(SSL_get_verify_result(c)!=X509_V_OK)die("verify");
      fprintf(stderr,"group=%s\n",SSL_group_to_name(s,SSL_get_negotiated_group(s)));}
    SSL_free(c);SSL_free(s);
  }
  printf("{\"cert\":\"%s\",\"group\":\"%s\",\"client_us\":%.1f,\"server_us\":%.1f,\"c2s\":%zu,\"s2c\":%zu,\"flights\":%d}\n",
         a,g,tc/N,ts/N,bc/N,bs/N,flights);
  return 0;
}
