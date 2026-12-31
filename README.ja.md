# OIDC PQC オーバーヘッド・ベンチマーク（可搬版）

[English](README.md) | **日本語**

OpenID ConnectのPQC対応（ML-DSAトークン署名、ハイブリッドTLS鍵合意、ML-DSA証明書）による性能オーバーヘッドを、任意のサーバやクラウドVMで計測し、環境間で比較するためのパッケージです。論文「Post-Quantum OpenID Connect」（[arXiv:2612.40065](https://arxiv.org/abs/2612.40065)）の計測（E1〜E3）と同じ内容を実行します。

**Python・ライブラリ・OpenSSLのバージョンはスクリプトが自動でそろえます。** システムにあるPythonやOpenSSLは使いません。

## すぐに始める

```
LABEL=aws-c7i-large INSTANCE_TYPE=c7i.large ./run.sh
```

これだけで、ツールチェーンの準備、計測、集計、結果のアーカイブ化まで行います。初回はツールチェーンの準備に5〜15分かかります（OpenSSLとcryptographyのビルド。2回目以降は数秒）。

コンパイラ、make、perl、curlがない場合は、インストールするか確認されます。確認なしで入れる場合は `AUTO_INSTALL_DEPS=1 ./run.sh` としてください（root以外ではsudoを使います）。

## 固定されるバージョン

| 対象 | バージョン | 固定方法 |
| --- | --- | --- |
| uv（Python管理ツール） | 0.14.0 | 公式リリースをSHA-256で検証 |
| OpenSSL | 3.6.5 | 公式tarballをSHA-256で検証し、`-O3` 付きの同じ設定でソースからビルド |
| Python | 3.13.18 | uvが配布するビルドを `.tools/python` に導入 |
| cryptography | 50.0.1 | 公式ソースをSHA-256で検証し、上記OpenSSL 3.6.5に静的リンクしてビルド |
| Rust（cryptographyのビルド用） | 1.100.1 | 公式rustup 1.29.4をSHA-256で検証。ビルド後に削除 |
| pyOpenSSL ほか | 26.5.1（cffi 2.1.1、pycparser 3.12） | `requirements.lock` でハッシュ固定 |

**E1〜E3のすべてが同じOpenSSL 3.6.5（`-O3`）を使います。** 配布されているcryptographyのwheelは、プラットフォームによって同梱OpenSSLのビルド条件が異なり、macOS arm64版は最適化なしでビルドされていて、ML-DSAなどが数倍遅く出ます。これを避けるため、cryptographyはソースからビルドします。実際に使われたOpenSSLのバージョンとコンパイルオプションは `env.json` の `cryptography.openssl_cflags` に記録されます。

値は `versions.env`、`requirements.lock`、`build-constraints.txt` にまとまっています。導入物はすべてこのフォルダ内の `.tools/`（約0.5GB）と `.venv/` に置かれ、システムには入りません。

Cコンパイラだけはシステムのものを使います（OpenSSLのビルドと計測ハーネスのコンパイル）。コンパイラのバージョンは結果の `env.json` に記録されます。

## 実行方法

### A. ネイティブ（Linux x86_64 / aarch64、macOS）

```
./run.sh                 # 本計測（2 vCPUで約10〜15分＋初回準備）
MODE=quick ./run.sh      # 動作確認（約2〜3分＋初回準備）
./setup.sh               # ツールチェーンの準備だけ行う
```

対応：glibc系Linux（Ubuntu、Debian、RHEL系、Amazon Linux、SUSE）とmacOS。Alpineなどmusl系はDockerを使ってください。

### B. Docker

```
docker build -t oidc-pqc-bench .
mkdir -p results
docker run --rm -v "$PWD/results:/bench/results" -e LABEL=aws-c7i-large -e INSTANCE_TYPE=c7i.large oidc-pqc-bench
```

イメージ内でも同じ `setup.sh` を使うため、ネイティブ実行とバージョンは同一です。

### 環境変数

| 変数 | 意味 | 既定値 |
| --- | --- | --- |
| `LABEL` | 比較表に出す環境名 | ホスト名 |
| `INSTANCE_TYPE` | インスタンスタイプ等（任意） | 空 |
| `NOTES` | メモ（任意） | 空 |
| `MODE` | `full` または `quick` | `full` |
| `SKIP` | 省略する実験（例：`"e3"`） | 空 |
| `AUTO_INSTALL_DEPS` | `1` で不足するOSパッケージを確認なしで導入 | `0` |
| `FORCE` | `1` で `setup.sh` がツールチェーンを作り直す | `0` |
| `KEEP_RUST` | `1` でビルド後もRustを残す | `0` |
| `OUT_ROOT` | 結果の出力先 | `./results` |

## 計測内容

| 実験 | 内容 | 所要時間の目安（2 vCPU） |
| --- | --- | --- |
| E1 | JWS（RS256/ES256/EdDSA/ML-DSA-44/65/87/複合署名）の署名・検証時間とトークンサイズ | 約1.5分 |
| E2 | TLS 1.3フルハンドシェイクのCPU時間と送信バイト数（証明書5種×鍵合意4種、1,500回×3） | 約5分 |
| E3 | OP・RP・RSを別プロセスで動かす認可コードフロー（7構成×新規/プール、500ログイン×3ラウンド） | 約5分 |

## 結果

`results/<LABEL>-<日時>/` に次のファイルができ、同名の `.tar.gz` にまとめられます。

- `env.json`：CPU、コア数、OS、仮想化、各バージョン、`pinned_ok`（固定バージョンどおりに実行できたか）。`cpu_detail` には、CPUのファミリーとモデル、キャッシュ容量、報告されたクロックを記録します。x86-64では、計測の前に測った実効クロックとTSCの周波数も入ります。仮想マシンの中で見えるクロックは公称値の場合があるので、測った値を使ってください。2026年12月31日より前の計測には `cpu_detail` がありません
- `jws.json`、`tls_raw.jsonl`、`e2e_runs.json`：生データ
- `summary.json`、`summary.md`：集計結果（中央値、構成A′比の増加率、WANモデル）

## 複数環境の比較

各環境の `.tar.gz` を1か所に集めて実行します。

```
.venv/bin/python tools/compare.py results/*.tar.gz data/cloud-xeon-2vcpu-sandbox -o compare
```

`compare.html`（環境一覧、主要な比率、E1〜E3の比較表）と `compare.csv`（1環境1行の主要指標）ができます。環境一覧の「Pinned toolchain」が `yes` でない結果は、バージョンが異なるため比較から外してください。`data/` の公開データ（下記）を比較に加えることもできます。

## 公開データ（`data/`）

論文で使った計測結果です。第1版は次の5台を使い、第2版は下の「提供いただいた計測結果」の2台を加えた7台を使っています。すべて同じ固定ツールチェーン（OpenSSL 3.6.5 `-O3`、cryptography 50.0.1をソースからビルド）で、`MODE=full` で計測しました。

| ディレクトリ | CPU | 備考 |
| --- | --- | --- |
| `apple-m6-mac-mini` | Apple M6 | Mac mini |
| `apple-m2-macbook-air` | Apple M2 | MacBook Air |
| `cloud-xeon-2vcpu-sandbox` | Intel Xeon（2 vCPU） | クラウドVM上のコンテナ。論文の基準環境 |
| `azure-epyc7763-4vcpu` | AMD EPYC 7763（4 vCPU） | Azure VM、Standard_D4as_v5 |
| `intel-celeron-n5095` | Intel Celeron N5095 | 小型PC |

次の3つは比較には使わず、記録として残しています。

- `apple-m2-macbook-air-wheel-unoptimized`：cryptographyの配布wheelを使った旧版での計測。同梱OpenSSLが最適化なしでビルドされており、ML-DSA-44署名が約9.5倍遅く出ています。ソースからビルドするようにした理由です。
- `azure-epyc7763-4vcpu-b4as-v2-burstable`：バースト型サイズ（Standard_B4as_v2）での当初の計測。ラン間で19%ばらついたため、Standard_D4as_v5での計測（3%）に差し替えました。
- `cloud-xeon-2vcpu-sandbox-wheel-openssl402`：論文初稿の計測（E1・E3はwheel同梱のOpenSSL 4.0.2を使用）。

`data/compare-7env.html` と `data/compare-7env.csv` は、第2版の7台を `tools/compare.py` でまとめたものです。ノートPCはトークンの計測（E1）だけです。`data/compare-5env.html` と `data/compare-5env.csv` は、第1版の5台を同じ方法で比べたものです。

### 提供いただいた計測結果

第三者が同じ固定ツールチェーンを使い、`MODE=full` で計測した結果です。論文の第1版より後の計測で、第2版に含めています。

| ディレクトリ | CPU | 備考 | 提供者 |
| --- | --- | --- | --- |
| `xeon-icelake-6vcpu-kvm` | Intel Xeon、Ice Lake（6 vCPU） | oVirt/KVMのゲスト。vCPUは1コアのソケット6個として見える構成。GCC 16.2.0 | Mayur Agnihotri, Head of Threat Research, StraightArc Technologies Pvt Ltd（[ORCID 0009-0007-0137-3780](https://orcid.org/0009-0007-0137-3780)） |
| `wsl2-x86_64-8vcpu` | Intel Core i5-8265U（8スレッド） | ノートPC。WSL2上のKali Linux。ほかの処理がない状態で、電源につないで計測。E1のみ。GCC 15.2.0 | Mayur Agnihotri（同上） |

`wsl2-x86_64-8vcpu-first-run` は記録として残したもので、比較には使いません。同じノートPCと同じツールチェーンによる最初の計測（全実験）で、負荷と電源の条件を整える前のものです。ML-DSA-44の署名はES256の30.2倍で、条件を整えた計測の20.6倍と大きく異なり、新規接続時のログイン時間の中央値はラウンド間で最大65.5%変動しました。バイト数はほかのすべての計測と一致しています。

### コンパイラとAVX-512の影響の確認

`data/openssl-variants/openssl-variants.json` は、CコンパイラとAVX-512がML-DSA-44に与える影響を別に調べた結果です。ハーネスの計測ではなく、クラウド上のXeon 1台（2.1 GHz、2 vCPU）で `openssl speed` を条件ごとに15回実行したものなので、E1の値とは比べないでください。どの条件も、`setup.sh` と同じオプションでOpenSSL 3.6.5をビルドしています。

| 条件 | ML-DSA-44の署名、中央値（µs） |
| --- | --- |
| GCC 13.3.0 | 542 |
| GCC 13.3.0、`OPENSSL_ia32cap` でAVX-512を無効化 | 581 |
| GCC 14.2.0 | 552 |
| Clang 18.1.3 | 485 |

共有の仮想マシンのため、1回ごとの値は438〜1,010 µsの幅がありました。再現するには、コンパイラごとにOpenSSLをビルドし（`CC=gcc-14 ./Configure --prefix=PREFIX --libdir=lib no-docs no-tests -O3`）、Linuxで次を実行します。

```
python3 tools/openssl_variants.py 15 out.json gcc13=PREFIX1 gcc13-noavx512=PREFIX1:noavx512 gcc14=PREFIX2 clang18=PREFIX3
```

## 正確に計測するための注意

- 計測中は他の負荷をかけないでください。クラウドではバースト型（AWSのt系など）を避け、専有に近いインスタンスを推奨します。
- 暗号処理単体（E1・E2）は、絶対値より比率（ML-DSA-44署名÷ES256署名など）の方が環境間で比べやすくなります。E2E（E3）の増加率はハーネスの固定費に左右されるため、構成A′との差（ms）もあわせて見てください。
- `MODE=quick` はばらつきが大きいため、比較には `full` の結果を使ってください。
- 通信はすべてループバックです。WANの影響は `summary.json` の `wan` にモデル値として出ます。

## 引用

このベンチマークやデータを利用する場合は、次の論文を引用してください。

```bibtex
@misc{fujie2026pqoidc,
  title         = {Post-Quantum {OpenID} {Connect}: Measuring the Performance Overhead of {ML-DSA} Token Signatures and Hybrid {TLS} in Authorization Code Flows},
  author        = {Fujie, Naohiro and Suzuki, Shigeya},
  year          = {2026},
  eprint        = {2612.40065},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CR},
  doi           = {10.48550/arXiv.2612.40065},
  url           = {https://arxiv.org/abs/2612.40065}
}
```

## ライセンス

MIT License（`LICENSE` を参照）。
