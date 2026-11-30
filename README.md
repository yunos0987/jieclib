# JiecLib

## 目次

- [概要](#概要)
- [対応ターゲット](#対応ターゲット)
- [必要環境](#必要環境)
- [Sysmac StudioでJiecLib内のライブラリを取り込む方法](#sysmac-studioでjieclib内のライブラリを取り込む方法)
- [JiecLibに含まれるライブラリ](#jieclibに含まれるライブラリ)
  - [array](#array)
  - [bitset](#bitset)
  - [bytes](#bytes)
  - [compress](#compress)
  - [container](#container)
  - [control](#control)
  - [convert](#convert)
  - [datetime](#datetime)
  - [encoding](#encoding)
  - [fft](#fft)
  - [hash](#hash)
  - [interp](#interp)
  - [json](#json)
  - [linalg](#linalg)
  - [math](#math)
  - [random](#random)
  - [signal](#signal)
  - [stats](#stats)
  - [string\_lib](#string_lib)
  - [vector](#vector)
- [利用例（samples）](#利用例samples)
- [JiecLib開発者向け](#jieclib開発者向け)
  - [サブモジュール含むリポジトリのクローン方法](#サブモジュール含むリポジトリのクローン方法)
  - [JiecLibのテスト方法](#jieclibのテスト方法)
- [ライセンス](#ライセンス)

## 概要

JiecLibは、<a href="https://www.graviness.com/iec_61131-3/">IEC 61131-3 ST言語</a>のライブラリです。

テスト対象POUのソースコード、および単体テストコードがIEC 61131-3 ST言語を拡張したテキスト形式で完結しているため、すべてをGitで構成管理できます。使用するIDEによっては生成AIを活用したIEC 61131-3プログラミングも可能です。

テキスト形式のコードをPLCメーカーのツールで取り込み可能な形式に変換するために、[IEC 61131-3 ⇄ IEC 61131-10変換ソフトウェア Jiecc](https://www.graviness.com/iec_61131-3/jiecc.html)を使用します。

主な対象は、オムロン社製の[Sysmac Studio](https://www.fa.omron.co.jp/products/family/3077/download/software.html)（[IEC 61131-10 XML](https://plcopen.org/sites/default/files/downloads/iec_61131-10_preview.pdf)対応）です。ライブラリごとに使えるターゲットは、[対応ターゲット](#対応ターゲット)を参照してください。

## 対応ターゲット

各ライブラリの `.iec` の先頭コメントの `$ jiecc ... -t <ターゲット>` の行が、そのライブラリが対応を宣言したターゲットです。CI は、宣言したすべてのターゲットでコンパイルします。ただし、Jiecc のコンパイルはどのターゲットでも通るので、コンパイルが通ることは、その開発環境で使えることを意味しません。宣言は、その開発環境（Sysmac Studio・KV Studio）でテストを実行して確かめたものだけにします。

<!-- target-table:begin -->
| ライブラリ | 宣言したターゲット |
|---|---|
| [array](./src/array) | omron |
| [bitset](./src/bitset) | omron |
| [bytes](./src/bytes) | omron |
| [compress](./src/compress) | omron |
| [container](./src/container) | keyence, omron |
| [control](./src/control) | omron |
| [convert](./src/convert) | omron |
| [datetime](./src/datetime) | omron |
| [encoding](./src/encoding) | omron |
| [fft](./src/fft) | omron |
| [hash](./src/hash) | omron |
| [interp](./src/interp) | omron |
| [json](./src/json) | omron |
| [linalg](./src/linalg) | omron |
| [math](./src/math) | omron |
| [random](./src/random) | keyence, omron |
| [signal](./src/signal) | omron |
| [stats](./src/stats) | omron |
| [string_lib](./src/string_lib) | keyence, omron |
| [sys](./src)（`src/` 直下の `sys.iec` など） | omron |
| [vector](./src/vector) | omron |
<!-- target-table:end -->

この表は `python scripts/target_table.py --update` で作ります。CI（`lint` ジョブ）が、ヘッダーと一致するかを確かめます。テンプレートだけのライブラリ（container）と `sys` は、テストのヘッダーを宣言とみなします。

開発環境で確かめた結果（L3: Sysmac Studio のシミュレータ、L4: KV Studio）は、Pull Request の本文に記録します。次の表は、その記録をまとめたものです。記録のないものは「未確認」です。

| ライブラリ | omron（Sysmac Studio） | keyence（KV Studio） |
|---|---|---|
| すべて | 未確認（記録なし） | 未確認（記録なし） |

この表は、作者が確かめた範囲を書き足していきます（まだ記録がありません）。

`sys`（`sys.iec`・`sys_conv.iec`）は omron だけを宣言していますが、keyence を宣言したライブラリ（string_lib・random・container）が include して使うので、keyence のビルドにも入ります。その確認は、それらのライブラリの L4 で行います。`sys` を変更した Pull Request は、L4 の欄も求められます（`scripts/check_pr_body.py` が include をたどります）。

- 三菱電機（mitsubishi）には対応しません。`src/sys.iec` などに三菱電機向けの分岐がありますが、完全ではありません（関数の `var_in_out` の扱いなど）。
- CODESYS（codesys）は、`src/sys_config.iec` に分岐がありますが、宣言したライブラリはありません。

## 必要環境

* [Jiecc 9.4.0以降](https://www.graviness.com/iec_61131-3/jiecc.html#Header.Jiecc%E3%81%AE%E3%83%80%E3%82%A6%E3%83%B3%E3%83%AD%E3%83%BC%E3%83%89%E3%81%A8%E5%AE%9F%E8%A1%8C%E6%96%B9%E6%B3%95)
  * IEC 61131-3テキストをIEC 61131-10 XMLに変換するコマンドラインの無料ソフトウェアです。
  * JiecLibのテスト（`test/`。JiecUnit v8.2.0を使います）の実行にも、Jiecc 9.4.0以降を使います。
  * Jiecc 9.4.0未満では、`{#error}`でコンパイルを止めます。
  * Jiecc 9.4.0、9.6.0、9.8.0で、`python scripts/run_tests.py`のすべての検査が通ることを確認しています。
* [Sysmac Studio](https://www.fa.omron.co.jp/products/family/3077/download/software.html)
  * 同梱のシミュレータでテスト可能です。必要に応じてPLC本体も入手してください。

## Sysmac StudioでJiecLib内のライブラリを取り込む方法

[string_lib](./src/string_lib/string_lib.iec) を例として示します。

1. JiecLibプロジェクトをクローンしてサブモジュールを初期化します。

```
$ git clone https://github.com/yunos0987/jieclib.git
$ cd jieclib
$ git submodule update --init --recursive
```

> サブモジュール（[JiecUnit](https://github.com/yunos0987/jiecunit)）は、`test/` のテストが使います。ライブラリ（`src/`）の XML を作るだけなら、初期化を省けます。

2. 次のコマンドを実行します。事前に [jiecc.exe](https://www.graviness.com/iec_61131-3/jiecc.html#Header.Jiecc%E3%81%AE%E3%83%80%E3%82%A6%E3%83%B3%E3%83%AD%E3%83%BC%E3%83%89%E3%81%A8%E5%AE%9F%E8%A1%8C%E6%96%B9%E6%B3%95) を jieclib ディレクトリ直下におくか、jiecc があるディレクトリへパスを通しておいてください。

```
$ jiecc ./src/string_lib/string_lib.iec -I./src -o ./src/string_lib/string_lib.xml -t omron
```

`./src/string_lib/string_lib.xml` が出力されます。

> XMLを生成するコマンドはライブラリごとに異なります。各ライブラリ（*.iec）の先頭にコマンドを記載しています。

3. 出力された `./src/string_lib/string_lib.xml` を Sysmac Studio の IEC 61131-10 インポート機能 [ ツール | IEC 61131-10 XML | インポート ] でインポートします。

![string_lib.xmlインポート完了後の画面](./docs/screen_stringlib_import_completed.png)

[string_lib](./src/string_lib/string_lib.iec) に含まれるPOU群（`String_charAt`、`String_lower` など）がインポートされます。

Jiecc を用意しない場合は、GitHub の [Releases](https://github.com/yunos0987/jieclib/releases) から、ターゲットごとの zip（`jieclib-X.Y.Z-omron.zip` など。5.0.0 以降）をダウンロードし、中の XML（例: `string_lib/string_lib.xml`）を取り込みます。各 XML は、そのライブラリが include するファイルの POU（`sys.iec` の `Console_*` など）も含むので、複数の XML を 1 つのプロジェクトに取り込むと、同じ POU が重なります。すでにある POU は、取り込みを省くか上書きしてください。テンプレートは zip に入っていません（マクロを選んで、Jiecc で具体化します）。

テンプレート（container など）の具体化の仕方と、プログラムからの使い方は、[利用例（samples）](#利用例samples) を参照してください。

## JiecLibに含まれるライブラリ

### [array](./src/array)

基本的な配列操作ライブラリです。`lreal` / `dint` の型別テンプレート対応。

IEC 61131-10 XML生成コマンド: `jiecc ./src/array/array.iec -I./src -o ./src/array/array.xml -t omron`

* **配列判定（正規配列）**（[array.iec](./src/array/array.iec)）
  * `Array_isRegular_lreal` / `Array_isRegular_dint`: 1次元配列の正規性判定
  * `Array_isRegular2d_x_lreal` / `Array_isRegular2d_x_dint`: 2次元配列の次元ごとの正規性判定
  * `Array_isRegular2d_lreal` / `Array_isRegular2d_dint`: 2次元配列の正規性判定
* **コピー**（[copy.iec](./src/array/copy.iec)）
  * `Array_copy_lreal` / `Array_copy_dint`: 全要素コピー
  * `Array_copy_x_lreal` / `Array_copy_x_dint`: 範囲指定コピー
* **埋め込み**（[fill.iec](./src/array/fill.iec)）
  * `Array_fill_lreal` / `Array_fill_dint`: 全要素を指定値で埋める
* **反転**（[reverse.iec](./src/array/reverse.iec)）
  * `Array_reverse_lreal` / `Array_reverse_dint`: 配列をin-placeで逆順にする
* **回転**（[rotate.iec](./src/array/rotate.iec)）
  * `Array_rotate_lreal` / `Array_rotate_dint`: 配列をin-placeで回転する（正のshiftで左回転、負で右回転）
* **インデックス検索・存在判定**（[search.iec](./src/array/search.iec)）
  * `Array_index_of_lreal` / `Array_index_of_dint`: 値の最初の出現インデックスを返す（見つからない場合は -1）
  * `Array_last_index_of_lreal` / `Array_last_index_of_dint`: 値の最後の出現インデックスを返す（見つからない場合は -1）
  * `Array_contains_lreal` / `Array_contains_dint`: 値が含まれるか判定する
* **集計**（[aggregate.iec](./src/array/aggregate.iec)）
  * `Array_min_lreal` / `Array_min_dint`: 最小値を返す
  * `Array_max_lreal` / `Array_max_dint`: 最大値を返す
  * `Array_min_index_lreal` / `Array_min_index_dint`: 最小値の配列インデックスを返す
  * `Array_max_index_lreal` / `Array_max_index_dint`: 最大値の配列インデックスを返す
* **等価判定**（[equivalence.iec](./src/array/equivalence.iec)）
  * `Array_equals_lreal` / `Array_equals_dint`: 2つの配列が等しいか判定する
* **ソート**（[sort.iec](./src/array/sort.iec)）
  * `Array_bubblesort_lreal` / `Array_bubblesort_dint`: バブルソート
  * `Array_mergesort_lreal` / `Array_mergesort_dint`: マージソート
  * `Array_quicksort_lreal` / `Array_quicksort_dint`: クイックソート

### [bitset](./src/bitset)

32ビット整数（`DWORD`）をビット集合として扱うライブラリです。個々のビットの設定・取得からビットフィールドの抽出・挿入まで対応します。

IEC 61131-10 XML生成コマンド: `jiecc ./src/bitset/bitset.iec -I./src -o ./src/bitset/bitset.xml -t omron`

| 関数（[bitset.iec](./src/bitset/bitset.iec)） | 説明 |
|---|---|
| `bitset_set` | 指定ビットを 1 にする |
| `bitset_clear` | 指定ビットを 0 にする |
| `bitset_test` | 指定ビットが 1 か判定する |
| `bitset_toggle` | 指定ビットを反転する |
| `bitset_popcount` | セットされているビット数を返す |
| `bitset_ffs` | 最下位の 1-bit の位置を返す（ない場合は -1） |
| `bitset_ffc` | 最下位の 0-bit の位置を返す（ない場合は -1） |
| `bitset_extract` | ビットフィールド [pos, pos+width-1] を右詰めで抽出する |
| `bitset_insert` | 右詰め値をビットフィールド [pos, pos+width-1] に埋め込む |

### [bytes](./src/bytes)

バイト列への詰め込み・取り出しと、エンディアンの入れ替えのライブラリです（[bytes.iec](./src/bytes/bytes.iec)）。通信の生データ（ソケット、Modbus のレジスタなど）と、PLC の変数の型との変換に使います。範囲外の読み書きは `eno := false` で知らせます。

| POU | 説明 |
|---|---|
| `Bytes_swapWord`・`Bytes_swapDword`・`Bytes_swapLword` | バイトの順を逆にする |
| `Bytes_get<T>`（T は `Word`・`Dword`・`Lword`・`Int`・`Uint`・`Dint`・`Udint`・`Lint`・`Ulint`・`Real`・`Lreal`） | バイト配列の `offset`（配列の下限からの位置）から値を読む。`big_endian`（既定 TRUE）で順序を選ぶ |
| `Bytes_put<T>`（同じ 11 個） | バイト配列の `offset` に値を書き、書き終えた次の `offset` を返す（続けて詰め込める） |
| `Bytes_getReg<T>`（T は `Dint`・`Udint`・`Real`・`Lint`・`Lreal`） | Modbus のレジスタ（WORD の配列）の 2 個（64 ビットは 4 個）から値を読む。既定は上位のワードが先（ABCD）。`swap_words` でワードの順を逆に（CDAB）、`swap_bytes` で各ワードのバイトの順を逆に（BADC）、両方で DCBA |
| `Bytes_putReg<T>`（同じ 5 個） | レジスタに値を書き、書き終えた次の `index` を返す |

* REAL・LREAL とビット列の変換は、標準の `real_to_dword` などを使わず、四則演算で IEEE 754 の形を組み立てます（ターゲットによって、ビットをそのまま移すか、数値として変換するかが違うため）。負の整数も、2 の補数を演算で組み立てます。
* -0.0 は +0.0 として書きます。NaN・無限大は書けます（NaN は `16#7FC00000` など）が、読み取りでは、指数がすべて 1 のビット列（無限大・NaN）をエラーにします（演算で作ると例外になる PLC があるため）。
* IEC 61131-10 XML生成コマンド: `jiecc ./src/bytes/bytes.iec -I./src -o ./src/bytes/bytes.xml -t omron`

### [compress](./src/compress)

データ圧縮ライブラリです。入力配列を `dat`、出力配列を `dst` という名前の `var_in_out` 引数で渡し、戻り値は `dst` に書き込んだバイト数（`dint` 型）です。

* **RLE（PackBits ランレングス符号化）**（[rle.iec](./src/compress/rle.iec)）
  * `rle_encode` / `rle_decode`
  * `offset`/`length` で入力範囲、`dst_offset` で出力先オフセットを指定可能
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/compress/rle.iec -I./src -o ./src/compress/rle.xml -t omron`
* **Huffman（動的ハフマン符号化）**（[huffman.iec](./src/compress/huffman.iec)）
  * `huffman_encode` / `huffman_decode`
  * 出力形式: 先頭4バイト（元データ長、big-endian）＋256バイト（符号長テーブル）＋ビットストリーム（MSBファースト）
  * `offset`/`length` で入力範囲を指定可能
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/compress/huffman.iec -I./src -o ./src/compress/huffman.xml -t omron`

### [container](./src/container)

テンプレートベースのコンテナライブラリです（`arraylist` / `linkedlist` / `dequeue` / `hashmap` / `orderedmap` / `linkedhashmap` / `hashset` / `orderedset` / `linkedhashset` / `stack` / `ringbuffer`）。

各コンテナは `#include` 時にマクロで型・容量・比較関数・ハッシュ関数などを指定してインスタンス生成します。

#### arraylist（[arraylist_template](./src/container/arraylist/arraylist_template.iec)）

固定長配列ベースの可変長リストです。

| 関数 | 説明 |
|---|---|
| `init` | 初期化 |
| `len` | 要素数取得 |
| `empty` | 空判定 |
| `clear` | 全要素削除 |
| `append` | 末尾追加 |
| `insert` | 指定位置挿入 |
| `set` | 指定位置更新 |
| `remove` | 指定位置削除 |
| `get` | 指定位置取得 |
| `contains` | 要素存在判定 |
| `index` | 要素位置検索 |
| `values` | 全要素取得 |
| `copy` | コピー |
| `equals` | 等価判定 |
| `hash` | ハッシュ値計算（`ArrayListElementHashFunction` 指定時） |

テスト用XML生成コマンド: `jiecc ./test/container/arraylist/test_arraylist.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/container/arraylist/test_arraylist.xml -t omron`

#### linkedlist（[linkedlist_template](./src/container/linkedlist/linkedlist_template.iec)）

doubly linked listベースの可変長リストです。

| 関数 | 説明 |
|---|---|
| `init` | 初期化 |
| `len` | 要素数取得 |
| `empty` | 空判定 |
| `clear` | 全要素削除 |
| `append` | 末尾追加 |
| `appendleft` | 先頭追加 |
| `insert` | 指定位置挿入 |
| `pop` | 末尾削除・取得 |
| `popleft` | 先頭削除・取得 |
| `remove` | 指定位置削除 |
| `get` | 指定位置取得 |
| `set` | 指定位置更新 |
| `contains` | 要素存在判定 |
| `index` | 要素位置検索 |
| `values` | 全要素取得 |
| `copy` | コピー |
| `equals` | 等価判定 |
| `hash` | ハッシュ値計算（`LinkedListElementHashFunction` 指定時） |

テスト用XML生成コマンド: `jiecc ./test/container/linkedlist/test_linkedlist.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/container/linkedlist/test_linkedlist.xml -t omron`

#### dequeue（[dequeue_template](./src/container/dequeue/dequeue_template.iec)）

固定長リングバッファベースの両端キューです。`DequeueCapacity`（任意）で容量を指定します。

| 関数 | 説明 |
|---|---|
| `init` | 初期化 |
| `append` | 末尾追加 |
| `appendleft` | 先頭追加 |
| `pop` | 末尾削除・取得 |
| `popleft` | 先頭削除・取得 |
| `first` | 先頭要素参照 |
| `last` | 末尾要素参照 |
| `contains` | 要素存在判定 |
| `elements` | 全要素取得 |
| `len` | 要素数取得 |
| `clear` | 全要素削除 |
| `empty` | 空判定 |
| `equals` | 等価判定 |
| `hash` | ハッシュ値計算（`DequeueItemHashFunction` 指定時） |
| `copy` | コピー |

テスト用XML生成コマンド: `jiecc ./test/container/dequeue/test_dequeue.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/container/dequeue/test_dequeue.xml -t omron`

#### hashmap（[hashmap_template](./src/container/hashmap/hashmap_template.iec)）

Robin Hood hashingベースの連想配列です。

| 関数 | 説明 |
|---|---|
| `init` | 初期化 |
| `upsert` | 挿入または更新 |
| `lookup` | キー検索・値取得 |
| `delete` | キー削除 |
| `contains` | キー存在判定 |
| `len` | 要素数取得 |
| `keys` | 全キー取得 |
| `values` | 全値取得 |
| `items` | 全キー・値ペア取得 |
| `equals` | 等価判定 |
| `hash` | ハッシュ値計算（`HashMapValueHashFunction` 指定時） |
| `empty` | 空判定 |
| `clear` | 全要素削除 |
| `copy` | コピー |

生成例（stringキー / dint値）:
```
{#define HashMapName mymap}
{#define HashMapCapacity 256}
{#define HashMapKeyType string[128]}
{#define HashMapKeyEqualsFunction String_equals}
{#define HashMapKeyHashFunction String_hash}
{#define HashMapValueType dint}
{#include <container/hashmap/hashmap_template.iec>}
```

テスト用XML生成コマンド: `jiecc ./test/container/hashmap/test_hashmap.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/container/hashmap/test_hashmap.xml -t omron`

#### orderedmap（[orderedmap_template](./src/container/orderedmap/orderedmap_template.iec)）

Robin Hood HashMap + 挿入順配列で順序を維持する連想配列です。

| 関数 | 説明 |
|---|---|
| `init` | 初期化 |
| `upsert` | 挿入または更新 |
| `lookup` | キー検索・値取得 |
| `delete` | キー削除 |
| `contains` | キー存在判定 |
| `len` | 要素数取得 |
| `keys` | 全キー取得（挿入順） |
| `values` | 全値取得（挿入順） |
| `items` | 全キー・値ペア取得（挿入順） |
| `equals` | 等価判定 |
| `hash` | ハッシュ値計算（`OrderedMapValueHashFunction` 指定時） |
| `empty` | 空判定 |
| `clear` | 全要素削除 |
| `copy` | コピー |

テスト用XML生成コマンド: `jiecc ./test/container/orderedmap/test_orderedmap.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/container/orderedmap/test_orderedmap.xml -t omron`

#### linkedhashmap（[linkedhashmap_template](./src/container/linkedhashmap/linkedhashmap_template.iec)）

Robin Hood HashMap + 双方向リンクで順序管理する連想配列です。`LinkedHashMapAccessOrder true` を指定するとアクセス順（LRU）モードになります。

| 関数 | 説明 |
|---|---|
| `init` | 初期化 |
| `upsert` | 挿入または更新 |
| `lookup` | キー検索・値取得（アクセス順モード時は順序更新） |
| `delete` | キー削除 |
| `contains` | キー存在判定 |
| `len` | 要素数取得 |
| `keys` | 全キー取得（挿入順/アクセス順） |
| `values` | 全値取得（挿入順/アクセス順） |
| `items` | 全キー・値ペア取得（挿入順/アクセス順） |
| `equals` | 等価判定 |
| `hash` | ハッシュ値計算（`LinkedHashMapValueHashFunction` 指定時） |
| `empty` | 空判定 |
| `clear` | 全要素削除 |
| `copy` | コピー |

テスト用XML生成コマンド: `jiecc ./test/container/linkedhashmap/test_linkedhashmap.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/container/linkedhashmap/test_linkedhashmap.xml -t omron`

#### hashset（[hashset_template](./src/container/hashset/hashset_template.iec)）

HashMapベースの集合です。

| 関数 | 説明 |
|---|---|
| `init` | 初期化 |
| `add` | 要素追加 |
| `add_all` | 複数要素追加 |
| `remove` | 要素削除 |
| `remove_all` | 複数要素削除 |
| `contains` | 要素存在判定 |
| `len` | 要素数取得 |
| `elements` | 全要素取得 |
| `equals` | 等価判定 |
| `hash` | ハッシュ値計算 |
| `empty` | 空判定 |
| `clear` | 全要素削除 |
| `copy` | コピー |

生成例（dint要素）:

`Dint_equals` と `Dint_hash` は、JiecLib にはありません。利用者が用意する関数です。等価判定の関数は、要素を 2 つ受け取り `bool` を返します。ハッシュの関数は、要素を 1 つ受け取り `udint` を返します。テンプレートを取り込む位置より前に定義します。`HashSetElementEqualsFunction` を省くと、`=` で比べます。

```
{#include <sys.iec>}
{#include <sys_conv.iec>}

function Dint_equals: bool
	_PROLOGUE_OF_FUNCTION_()
	var_input
		lhs: dint;
		rhs: dint;
	end
	Dint_equals := lhs = rhs;
end

function Dint_hash: udint
	_PROLOGUE_OF_FUNCTION_()
	var_input
		self: dint;
	end
	Dint_hash := dword_to_udint(dint_to_dword(self));
end

{#define HashSetName myset}
{#define HashSetCapacity 256}
{#define HashSetElementType dint}
{#define HashSetElementEqualsFunction Dint_equals}
{#define HashSetElementHashFunction Dint_hash}
{#include <container/hashset/hashset_template.iec>}
```

テスト用XML生成コマンド: `jiecc ./test/container/hashset/test_hashset.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/container/hashset/test_hashset.xml -t omron`

#### orderedset（[orderedset_template](./src/container/orderedset/orderedset_template.iec)）

OrderedMapベースの挿入順を維持する集合です。

| 関数 | 説明 |
|---|---|
| `init` | 初期化 |
| `add` | 要素追加 |
| `add_all` | 複数要素追加 |
| `remove` | 要素削除 |
| `remove_all` | 複数要素削除 |
| `contains` | 要素存在判定 |
| `len` | 要素数取得 |
| `elements` | 全要素取得（挿入順） |
| `equals` | 等価判定（挿入順考慮） |
| `hash` | ハッシュ値計算（挿入順考慮） |
| `empty` | 空判定 |
| `clear` | 全要素削除 |
| `copy` | コピー |

テスト用XML生成コマンド: `jiecc ./test/container/orderedset/test_orderedset.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/container/orderedset/test_orderedset.xml -t omron`

#### linkedhashset（[linkedhashset_template](./src/container/linkedhashset/linkedhashset_template.iec)）

LinkedHashMapベースの挿入順を維持する集合です。`LinkedHashSetAccessOrder true` を指定するとアクセス順（LRU）モードになります。

| 関数 | 説明 |
|---|---|
| `init` | 初期化 |
| `add` | 要素追加（アクセス順モード時は既存要素を末尾へ移動） |
| `add_all` | 複数要素追加 |
| `remove` | 要素削除 |
| `remove_all` | 複数要素削除 |
| `contains` | 要素存在判定 |
| `len` | 要素数取得 |
| `elements` | 全要素取得（挿入順/アクセス順） |
| `equals` | 等価判定（順序考慮） |
| `hash` | ハッシュ値計算（順序考慮） |
| `empty` | 空判定 |
| `clear` | 全要素削除 |
| `copy` | コピー |

テスト用XML生成コマンド: `jiecc ./test/container/linkedhashset/test_linkedhashset.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/container/linkedhashset/test_linkedhashset.xml -t omron`

#### stack（[stack_template](./src/container/stack/stack_template.iec)）

固定長配列ベースのLIFOスタックです。

| 関数 | 説明 |
|---|---|
| `init` | 初期化 |
| `push` | 要素をスタックトップへ追加 |
| `pop` | スタックトップの要素を取り出して削除 |
| `peek` | スタックトップの要素を参照（削除しない） |
| `len` | 要素数取得 |
| `empty` | 空判定 |
| `clear` | 全要素削除 |
| `equals` | 等価判定（底から頂の順） |
| `hash` | ハッシュ値計算（`StackElementHashFunction` 指定時） |
| `copy` | コピー |

生成例（dint要素）:

`Dint_equals` と `Dint_hash` は、利用者が用意する関数です。定義の例は、[hashset](#hashsethashset_template) の生成例にあります。どちらのマクロも省けます。`StackElementEqualsFunction` を省くと `=` で比べ、`StackElementHashFunction` を省くと `hash` を生成しません。

```
{#define StackName dint}
{#define StackCapacity 64}
{#define StackElementType dint}
{#define StackElementEqualsFunction Dint_equals}
{#define StackElementHashFunction Dint_hash}
{#include <container/stack/stack_template.iec>}
```

テスト用XML生成コマンド: `jiecc ./test/container/stack/test_stack.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/container/stack/test_stack.xml -t omron`

#### ringbuffer（[ringbuffer_template](./src/container/ringbuffer/ringbuffer_template.iec)）

FIFO形式のリングバッファです。`overwrite=true` で初期化すると、バッファが満杯の場合に最も古いデータを上書きします（最新ログの記録に適しています）。

| 関数 | 説明 |
|---|---|
| `init` | 初期化（容量と上書きモード指定） |
| `enqueue` | 要素追加 |
| `dequeue` | 要素取り出し |

`init` の容量（`buf_size`）は、1 以上、要素の配列の大きさ以下にします。容量が範囲外のとき、`init`・`enqueue`・`dequeue` は `eno` を偽にします。

テスト用XML生成コマンド: `jiecc ./test/container/ringbuffer/test_ringbuffer.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/container/ringbuffer/test_ringbuffer.xml -t omron`

### [control](./src/control)

制御のライブラリです（[control.iec](./src/control/control.iec)）。周期は引数 `sample_time`（秒）で受け取り、引数の誤りは `eno := false` で知らせます（出力と状態は前回のまま）。入力 `reset` が真のとき、状態を初期値に戻します。

| POU | 種類 | 説明 |
|---|---|---|
| `Control_pid` | ファンクションブロック | 並列形の PID（`kp * e + ki * ∫e + kd * 微分`）。出力の上下限、アンチワインドアップ（上下限に達したら、その向きの積分を止める）、手動・自動の切替（切り替えても出力が飛ばない）、微分先行（測定値の微分）、不完全微分（時定数 `derivative_filter`） |
| `Control_ramp` | ファンクションブロック | 目標値へ、毎秒 `rate` 以内の変化で近づける |

* IEC 61131-10 XML生成コマンド: `jiecc ./src/control/control.iec -I./src -o ./src/control/control.xml -t omron`
* 使い方は、[samples/pid_loop](./samples/pid_loop) を参照してください。
* NJ/NX には、オートチューニング付きの 2 自由度 PID（`PIDAT`・`PIDAT_HeatCool`）と、多段のプログラムパターン（`AC_StepProgram`）があります。omron でしか使わない場合は、標準命令も検討してください。これらの POU は、簡素で、ベンダーをまたいで同じ書き方で使え、テストで振る舞いを確かめられます。

### [convert](./src/convert)

文字列と数値の変換のライブラリです（[convert.iec](./src/convert/convert.iec)）。どのターゲットでも同じ規則・同じエラー検出で変換します。不正な文字列や範囲外の値は `eno := false` で知らせます。

| POU | 説明 |
|---|---|
| `Convert_stringToDint`・`Convert_stringToLint` | 10 進の整数の文字列を変換する。前後の空白・タブ、先頭の `+`、数字の間の `_`（IEC 61131-3 のリテラルと同じ規則。`1_000`）を許す |
| `Convert_stringToLreal` | 10 進の実数の文字列（`-1.5e-3`、`.5`、`5.` など）を変換する。`nan`・`inf` は受け付けない |
| `Convert_stringToBool` | `true`・`false`・`1`・`0`（大文字・小文字を区別しない） |
| `Convert_hexToDword`・`Convert_hexToLword` | 16 進の文字列（接頭辞 `0x`・`16#` は任意。`16#FF_FF` も可）を変換する |
| `Convert_scanDint`・`Convert_scanLint`・`Convert_scanLreal` | 文字列の途中（`pos`）から数を読み、`pos` を読み終えた次の位置に進める（電文の解析に使う） |
| `Convert_lrealToFixed` | 小数点以下の桁数を決めた固定小数点の文字列にする（ちょうど半分は 0 から遠い方へ丸める） |
| `Convert_lrealToGeneral` | C の `%g` に近い短い文字列にする（有効数字は 1〜15 桁で、既定 15 桁。`0.1`・`1.5e-7`・`1e+20`）。出力は JSON の数値の文法に合う |

* `Convert_stringToLreal` は、有効数字 15 桁以内で、最後の桁の 10 進の指数が -22〜22 なら正しく丸めます。それ以外は最後の桁が 1 ずれることがあります（相対誤差は 1e-15 程度）。
* `Convert_lrealToFixed` は、LREAL の 2 進の値そのものを丸めます（`1.005` は 1.00499999… なので、小数 2 桁で `1.00`）。`Convert_lrealToGeneral` は、10 のべき乗を掛けてから丸めるので、最後の桁が 2 進の値と 1 ずれることがあり、ちょうど半分は切り上げます（`0.25` の 1 桁は `0.3`）。
* IEC 61131-10 XML生成コマンド: `jiecc ./src/convert/convert.iec -I./src -o ./src/convert/convert.xml -t omron`

### [datetime](./src/datetime)

日付と時刻（DT）のライブラリです（[datetime.iec](./src/datetime/datetime.iec)）。年月日・時分秒との変換、日・月の加算、Unix 時刻、ISO 8601（RFC 3339）の文字列との変換を行います。扱う範囲は 1970-01-01T00:00:00〜2399-12-31T23:59:59.999999999 で、範囲外の入力・結果は `eno := false` で知らせます。

| POU | 説明 |
|---|---|
| `DateTime_isLeapYear`・`DateTime_daysInMonth` | 閏年か、月の日数（年は 1970〜2399） |
| `DateTime_make` | 年・月・日・時・分・秒・ナノ秒から DT を作る（存在しない日付、うるう秒の 60 はエラー） |
| `DateTime_split` | DT を年・月・日・時・分・秒・ナノ秒に分ける（出力は `year`・`month`・`day`・`hour_of_day`・`minute`・`second`・`nanosecond`） |
| `DateTime_dayOfWeek`・`DateTime_dayOfYear` | 曜日（ISO 8601 の番号。月曜 1〜日曜 7）、年内の日（1〜366） |
| `DateTime_addDays`・`DateTime_addMonths` | 日・月を足す（負で引く）。月の加算で、新しい月にない日は月末にする（1 月 31 日 + 1 か月 = 2 月 28 日か 29 日） |
| `DateTime_toUtc` | 現地時刻を UTC にする（時差を分で渡す。+09:00 は 540。範囲は -1439〜1439。タイムゾーンの表・夏時間は持たない） |
| `DateTime_toUnixSeconds`・`DateTime_fromUnixSeconds`・`DateTime_toUnixMillis`・`DateTime_fromUnixMillis` | Unix 時刻（秒・ミリ秒。LINT）との変換。秒未満は切り捨てる |
| `DateTime_diffSeconds` | 2 つの DT の差（秒。秒未満は 0 の方向へ切り捨てる） |
| `DateTime_toIso8601` | `2026-12-02T09:30:00+09:00` の形の文字列にする。小数秒は 0・3・6・9 桁（切り捨て）。時差 0 は `Z`（`use_z` で `+00:00` にもできる）。時刻は変換しない |
| `DateTime_fromIso8601` | `YYYY-MM-DD`・`YYYY-MM-DDThh:mm`・`…:ss`・`…:ss.f`（小数 1〜9 桁）に、時差（`Z`・`+hh:mm`・`-hh:mm`・`+hhmm`）が続く文字列を読む。`T` の代わりに空白も可。時刻は書かれたまま返し、時差は出力 `offset_minutes`・`has_offset` で返す |

* 暦の計算は整数だけで行い、DT との変換だけをターゲットごとに分けています。OMRON は `DtToDateStruct`・`DateStructToDt`（`_sDT`）を使い、jier は TIME の加減算で計算します。
* 1970 年より前と 2400 年以後は扱いません（OMRON の DT の範囲は 1970-01-01〜2554-07-21）。うるう秒は扱いません。
* `DateTime_fromIso8601` は大文字の `T`・`Z` だけを受け付け、前後の空白はエラーにします。
* IEC 61131-10 XML生成コマンド: `jiecc ./src/datetime/datetime.iec -I./src -o ./src/datetime/datetime.xml -t omron`

### [encoding](./src/encoding)

エンコーディング関連ライブラリです。

* **Base64**（[base64.iec](./src/encoding/base64.iec)）
  * `base64encode` / `base64decode`
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/encoding/base64.iec -I./src -o ./src/encoding/base64.xml -t omron`
* **Base64URL**（RFC 4648 §5、URL-safe・パディングなし）（[base64url.iec](./src/encoding/base64url.iec)）
  * `base64url_encode` / `base64url_decode`
  * JWT・OAuth2 などの Web API で使われる `-`/`_` ベースの Base64 亜種
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/encoding/base64url.iec -I./src -o ./src/encoding/base64url.xml -t omron`
* **Percent（URLエンコード）**（[percent.iec](./src/encoding/percent.iec)）
  * `percentencode` / `percentdecode`
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/encoding/percent.iec -I./src -o ./src/encoding/percent.xml -t omron`
* **Hex**（[hex.iec](./src/encoding/hex.iec)）
  * `hexencode` / `hexdecode`
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/encoding/hex.iec -I./src -o ./src/encoding/hex.xml -t omron`
* **JSON文字列エスケープ**（RFC 8259）（[json_string.iec](./src/encoding/json_string.iec)）
  * `json_escape` / `json_unescape`
  * REST API へ JSON ペイロードを送信する際の文字列値のエスケープ／アンエスケープ
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/encoding/json_string.iec -I./src -o ./src/encoding/json_string.xml -t omron`
* **BCD（Packed BCD）**（[bcd.iec](./src/encoding/bcd.iec)）
  * `bcd_encode` / `bcd_decode`
  * HMI・計量器・Modbus 機器など産業機器との通信で使われる Packed BCD 形式
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/encoding/bcd.iec -I./src -o ./src/encoding/bcd.xml -t omron`

### [fft](./src/fft)

高速フーリエ変換（FFT）のライブラリです（[fft.iec](./src/fft/fft.iec)）。複素数の FFT と逆変換、実数の信号の FFT と逆変換、スペクトルの振幅・パワー・位相、窓関数があります。振動の周波数分析などに使います。畳み込み・相関・dB 変換・ピークの検出はありません（ピークの探し方は利用例を参照してください）。

| POU | 種類 | 説明 |
|---|---|---|
| `Fft_forward(re, im)` | 関数 | 複素数の FFT（その場で変換。スケーリングなし） |
| `Fft_inverse(re, im)` | 関数 | 複素数の逆 FFT（その場で変換。1/N 倍） |
| `Fft_rfft(samples, out_re, out_im)` | 関数 | 実数の信号 N 点の FFT。片側の N/2 + 1 点を出す（NumPy の `rfft` と同じ値） |
| `Fft_irfft(in_re, in_im, samples)` | 関数 | `Fft_rfft` の逆変換。片側の M 点から実数の信号 2(M - 1) 点を出す（NumPy の `irfft` と同じ値） |
| `Fft_amplitude(re, im, window_gain, amplitude)` | 関数 | 片側スペクトルの振幅（物理的な振幅。窓の補正つき） |
| `Fft_power(re, im, window_gain, power)` | 関数 | 片側スペクトルのパワー（合計が信号の二乗平均になる） |
| `Fft_phase(re, im, phase)` | 関数 | 位相 `atan2(im, re)`（ラジアン） |
| `Fft_window_rectangular(window_values)` | 関数 | 矩形窓（すべて 1.0） |
| `Fft_window_hann(window_values)` | 関数 | Hann 窓 |
| `Fft_window_hamming(window_values)` | 関数 | Hamming 窓 |
| `Fft_window_blackman(window_values)` | 関数 | Blackman 窓 |
| `Fft_window_flattop(window_values)` | 関数 | フラットトップ窓 |
| `Fft_window_gain(window_values)` | 関数 | 窓の係数の平均（コヒーレントゲイン）を返す |

使用例（256 点の信号に Hann 窓を掛けて、振幅スペクトルを求める）:

```
var
	samples: array[0..255] of lreal;
	hann_window: array[0..255] of lreal;
	windowed: array[0..255] of lreal;
	spec_re: array[0..128] of lreal;
	spec_im: array[0..128] of lreal;
	amplitude: array[0..128] of lreal;
	gain: lreal;
end
Fft_window_hann(window_values:=hann_window);
gain := Fft_window_gain(window_values:=hann_window);
Vector_elementwise_mul(a:=samples, b:=hann_window, result:=windowed);
Fft_rfft(samples:=windowed, out_re:=spec_re, out_im:=spec_im);
Fft_amplitude(re:=spec_re, im:=spec_im, window_gain:=gain, amplitude:=amplitude);
// amplitude[k] is the amplitude at k * fs / 256 Hz (fs: the sampling frequency).
```

#### 仕様

* **定義と正規化**: NumPy（`numpy.fft`）と同じです。
  * 順変換: `X[k] = Σ_{n=0}^{N-1} x[n] · exp(-2πi·k·n/N)`（k = 0〜N-1）。スケーリングはしません（1 倍）。
  * 逆変換: `x[n] = (1/N) · Σ_{k=0}^{N-1} X[k] · exp(+2πi·k·n/N)`。1/N 倍するので、順変換の後に逆変換すると元に戻ります。
* **点の数**: FFT の点の数 N は 2 のべき乗（1, 2, 4, 8, …）に限ります。それ以外の N は `eno := false` です。アルゴリズムは、ビット反転の並べ替えと、基数 2 の Cooley-Tukey の繰り返し（再帰なし）です。複素数の FFT（`Fft_forward`・`Fft_inverse`）は N = 1 も受け付け、そのまま返します。実数の FFT（`Fft_rfft`・`Fft_irfft`）は N が 2 以上です。
* **複素数の持ち方**: 複素数の列は、実部の配列 `re` と虚部の配列 `im` の 2 つの `lreal` の配列で渡します（`var_in_out` の可変長配列。構造体の型はありません）。配列は正規配列（下限が 0、要素数 1 以上）にします。
* **配列の長さ**:
  * `Fft_forward`・`Fft_inverse`: `re` と `im` は同じ N 要素。結果で上書きします。
  * `Fft_rfft`: `samples` は N 要素（変えません）。`out_re`・`out_im` は N/2 + 1 要素。
  * `Fft_irfft`: `in_re`・`in_im` は同じ M 要素（M は 2 以上。変えません）。`samples` は N = 2(M - 1) 要素で、N は 2 のべき乗。
  * `Fft_amplitude`・`Fft_power`: `re`・`im`・出力は同じ M 要素（M は 2 以上）。N = 2(M - 1) として計算します。2 のべき乗でなくてもかまいません。
  * `Fft_phase`: `re`・`im`・`phase` は同じ要素数（1 以上）。
  * 窓関数: `window_values` は 1 以上の任意の長さ（2 のべき乗でなくてよい）。
* **実行の時間**: どの関数も、1 回の呼び出しで変換を終えます（複数の周期に分けるファンクションブロックではありません）。N 点の複素 FFT は、(N/2)·log2(N) 回のバタフライ（それぞれ複素数の掛け算 1 回）と、N - 1 回の `cos`・`sin` の計算です。N = 1024 なら 5120 回のバタフライです。実数の FFT は N/2 点の複素 FFT と、N/2 回程度の前後の処理です。大きな N を使うときは、タスクの周期に収まるかを確かめてください。
* **回転因子**: 回転因子 `exp(∓2πi·j/L)` は、使うたびに `cos` と `sin` で計算します。漸化式（誤差がたまる）や、利用者が渡す表は使いません。
* **実数の FFT**: `Fft_rfft` は、N 点の実数の信号を N/2 点の複素数 `z[n] = x[2n] + i·x[2n+1]` に詰め、N/2 点の複素 FFT をした後、偶数番目と奇数番目のスペクトルに分けて合成します（`X[k] = E[k] + exp(-2πi·k/N)·O[k]`）。出力は片側の N/2 + 1 点（k = 0〜N/2）で、残りの半分は `X[N-k] = conj(X[k])` です。`out_im[0]` と `out_im[N/2]` は 0 です。作業用の配列は要りません（`out_re`・`out_im` を使います）。`Fft_irfft` はその逆で、同じく N/2 点の複素 FFT を使います（作業用に `samples` を使います）。`in_im[0]`（直流）と `in_im[M-1]`（ナイキスト周波数）は無視します（NumPy と同じ）。
* **振幅**（`Fft_amplitude`）: 正弦波の振幅そのもの（物理的な振幅）を返します。k = 0（直流）と k = N/2（ナイキスト周波数）は `|X[k]| / N`、それ以外は `2·|X[k]| / N` で、さらに `window_gain` で割ります。振幅 A の正弦波の周波数がちょうどビン k（周波数 `k · fs / N`、fs はサンプリング周波数）にあれば、`amplitude[k] = A` です。一定のオフセットは `amplitude[0]` になります。
* **パワー**（`Fft_power`）: 片側のパワーです。k = 0 と k = N/2 は `|X[k]|² / N²`、それ以外は `2·|X[k]|² / N²` で、さらに `window_gain²` で割ります。`window_gain = 1` のとき、パワーの合計は信号の二乗平均 `mean(x[n]²)` に等しくなります（パーセバルの定理）。振幅 A の正弦波は `A² / 2` です。
* **位相**（`Fft_phase`）: `atan2(im[k], re[k])`（ラジアン、-π〜π）。`Math_atan2`（[atan2.iec](./src/math/atan2.iec)）を使います。`A·cos(2π·k·n/N + φ)` のビン k の位相は φ です。振幅が 0 に近いビンの位相には意味がありません。
* **窓の補正**: `window_gain` は窓の係数の平均（コヒーレントゲイン、`Fft_window_gain` の値）です。窓を掛けると振幅が係数の平均の倍率で小さくなるので、`Fft_amplitude`・`Fft_power` に渡して補正します。既定値は 1.0（窓なし）で、0 より大きくなければいけません。
* **窓関数**: 窓ごとに別の関数です。FFT 用の周期的な定義（長さ L、分母 L。SciPy の `get_window(..., fftbins=True)` と同じ）で、`w[n] = Σ_k (-1)^k · a_k · cos(2π·k·n/L)`（n = 0〜L-1）です。長さ 1 の窓は 1.0 です（SciPy と同じ）。窓を信号に掛けるには、`Vector_elementwise_mul`（[arithmetic.iec](./src/vector/arithmetic.iec)）を使います（専用の関数はありません）。

  | 窓 | 係数 | 係数の平均（L が十分大きいとき） |
  |---|---|---|
  | 矩形（`Fft_window_rectangular`） | すべて 1.0 | 1 |
  | Hann（`Fft_window_hann`） | a0 = 0.5, a1 = 0.5 | 0.5 |
  | Hamming（`Fft_window_hamming`） | a0 = 0.54, a1 = 0.46 | 0.54 |
  | Blackman（`Fft_window_blackman`） | a0 = 0.42, a1 = 0.5, a2 = 0.08 | 0.42 |
  | フラットトップ（`Fft_window_flattop`） | a0 = 0.21557895, a1 = 0.41663158, a2 = 0.277263158, a3 = 0.083578947, a4 = 0.006947368（SciPy の `flattop` と同じ） | 0.21557895 |

  フラットトップ窓は、ビンの間の振幅の誤差が小さいので、振幅を測るのに向きます。係数の一部はわずかに負になります。
* **誤り**: 次のときは `eno := false` を返し、出力と `var_in_out` の配列を変えません。
  * 配列が正規配列でない（下限が 0 でない、など）
  * FFT の N が 2 のべき乗でない（`Fft_rfft`・`Fft_irfft` は N が 2 未満も）
  * 長さが合わない（`re` と `im`、`Fft_rfft` の出力が N/2 + 1 要素でない、`Fft_irfft` の出力が 2(M - 1) 要素でない、スペクトルの関数の出力が入力と同じ要素数でない）
  * `Fft_amplitude`・`Fft_power` の M が 2 未満、または `window_gain` が 0 以下

* IEC 61131-10 XML生成コマンド: `jiecc ./src/fft/fft.iec -I./src -o ./src/fft/fft.xml -t omron`
* 使い方は、[samples/fft_vibration](./samples/fft_vibration) を参照してください。

### [hash](./src/hash)

ハッシュ関連ライブラリです。各関数は文字列入力版（`_string`）とバイト配列入力版（`_bytes`、`offset`/`length` 指定可）を提供します。

* **CRC32**（[crc32.iec](./src/hash/crc32.iec)）
  * `CRC32_string` / `CRC32_bytes`
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/hash/crc32.iec -I./src -o ./src/hash/crc32.xml -t omron`
* **CRC-16**（[crc16.iec](./src/hash/crc16.iec)）
  * `CRC16_modbus`（CRC-16/MODBUS）/ `CRC16_ccittFalse`（CRC-16/CCITT-FALSE）/ `CRC16_xmodem`（CRC-16/XMODEM）: バイト配列の CRC を `word` で返します（`offset`/`length` 指定可。作業用の配列は要りません）。引数 `crc_init` に前の配列の結果を渡すと、2 つの配列にまたがる電文の CRC を続けて計算できます。
  * `CRC16_toHex`: CRC を 4 桁の 16 進文字列（小文字）にします。
  * Modbus RTU の電文には、CRC を下位バイト、上位バイトの順に付けます。例: 要求 `01 03 00 00 00 0A` の CRC は `16#CDC5` なので、電文は `01 03 00 00 00 0A C5 CD` です。
    ```
    crc := CRC16_modbus(dat:=frame, offset:=0, length:=6);
    frame[6] := word_to_byte(crc and word#16#00FF);              // C5
    frame[7] := dint_to_byte(word_to_dint(crc) / 256);           // CD
    ```
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/hash/crc16.iec -I./src -o ./src/hash/crc16.xml -t omron`
* **チェックサム**（[checksum.iec](./src/hash/checksum.iec)）
  * `Checksum_sum8`（8 ビットの和）/ `Checksum_xor8`（全バイトの XOR）/ `Checksum_lrc`（Modbus ASCII の LRC。16 進文字を 2 進のバイトに戻した後のバイト列に使います）
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/hash/checksum.iec -I./src -o ./src/hash/checksum.xml -t omron`
* **MD5**（[md5.iec](./src/hash/md5.iec)）
  * `MD5_string` / `MD5_bytes`
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/hash/md5.iec -I./src -o ./src/hash/md5.xml -t omron`
* **SHA-1**（[sha1.iec](./src/hash/sha1.iec)）
  * `SHA1_string` / `SHA1_bytes`
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/hash/sha1.iec -I./src -o ./src/hash/sha1.xml -t omron`
* **SHA-256**（[sha256.iec](./src/hash/sha256.iec)）
  * `SHA256_string` / `SHA256_bytes`
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/hash/sha256.iec -I./src -o ./src/hash/sha256.xml -t omron`
* **SHA-512**（[sha512.iec](./src/hash/sha512.iec)）
  * `SHA512_string` / `SHA512_bytes`
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/hash/sha512.iec -I./src -o ./src/hash/sha512.xml -t omron`

### [interp](./src/interp)

補間テーブルのライブラリです（[interp.iec](./src/interp/interp.iec)）。テーブルは `var_in_out` の可変長配列で渡すので、定数のテーブルは変数に入れてから渡します。

| 関数 | 説明 |
|---|---|
| `Interp_linear1d(x_table, y_table, x_value, count := -1, extrapolate := false)` | 折れ線の線形補間。`x_table` は使う点の範囲で狭義の昇順。`count` で先頭から使う点の数を決める（末尾を使わないテーブルのため。-1 は全要素）。範囲外は、`extrapolate` が偽なら端の値、真なら端の区間を延長する。1 回の走査（点の数に比例する時間）で、昇順の確認と区間の探索を行う |
| `Interp_linear2d(x_axis, y_axis, table, x_value, y_value, x_count := -1, y_count := -1)` | 2 次元テーブルの双線形補間。`table[i, j]` が `(x_axis[i], y_axis[j])` の値。範囲外は端の値 |

使用例（ヒーターの温度から出力の上限を決める）:

```
var
	temps: array[0..3] of lreal := [0.0, 100.0, 200.0, 300.0];
	limits: array[0..3] of lreal := [100.0, 80.0, 50.0, 20.0];
	limit: lreal;
end
limit := Interp_linear1d(x_table:=temps, y_table:=limits, x_value:=current_temp);
```

* IEC 61131-10 XML生成コマンド: `jiecc ./src/interp/interp.iec -I./src -o ./src/interp/interp.xml -t omron`
* NJ/NX の `ScaleTrans` は 2 点の直線変換です。この関数は多点の折れ線で、ほかのベンダーでも同じ書き方で使えます。

### [json](./src/json)

JSON（RFC 8259）の組み立てと読み取りのライブラリです（[json.iec](./src/json/json.iec)）。MQTT・HTTP で送る JSON を作り、受け取った JSON から値を取り出します。JSON の文字列は、STRING（OMRON は 1,986 バイト）に収まる大きさに限ります。

組み立て（`JsonWriter_t` を `var_in_out` で渡します）:

| POU | 説明 |
|---|---|
| `Json_writerInit` | 空にする |
| `Json_beginObject`・`Json_endObject`・`Json_beginArray`・`Json_endArray` | オブジェクト・配列を開く・閉じる |
| `Json_addString`・`Json_addDint`・`Json_addLint`・`Json_addLreal`・`Json_addBool`・`Json_addNull` | 値を書く。オブジェクトの中では `key` が要り、配列の中と最上位では `key` を空にする |
| `Json_writerText` | できた JSON の文字列を返す（失敗していた、または閉じていない入れ子があればエラー） |

一度失敗すると（STRING に収まらない、キーが文脈に合わない、深さが `JSON_MAX_DEPTH`（既定 16）を超える、NaN・無限大を書こうとしたなど）、以後の呼び出しはすべて失敗し、文字列は変わりません。最後に `Json_writerText` の `eno` を確かめれば、途中の失敗も分かります。

読み取り（パス `a.b[2].c` で値を 1 つ探します。木は作りません）:

| POU | 説明 |
|---|---|
| `Json_exists` | パスの値があるか（無いときは FALSE を返し、エラーにしない） |
| `Json_getString`・`Json_getDint`・`Json_getLint`・`Json_getLreal`・`Json_getBool` | 値を取り出す。型が違えばエラー。整数の取り出しで小数点・指数があればエラー |
| `Json_isNull` | 値が null か |
| `Json_count` | 配列の要素数、オブジェクトのメンバー数 |
| `Json_getRaw` | 値の JSON の文字列そのもの（入れ子の一部を、別の呼び出しに渡す） |
| `Json_validate` | 文字列の全体が正しい JSON か |

* パスは `''`（全体）、`name`、`a.b`、`items[2]`、`items[2].id`、`[0]` の形です。キーに `.`・`[`・`]` を含むものは指定できません。同じキーが 2 つあれば、先のものを使います。
* 取り出しの関数は、値までの途中だけを読んで確かめます。全体を確かめるときは `Json_validate` を使います。
* 文字列の UTF-8 の文字は、そのまま書き、そのまま読みます（正しい UTF-8 かは確かめません）。`\uXXXX` は U+0001〜U+007F だけを読みます（途中のキーにそれ以外があっても、そのキーを飛ばして探します）。
* 空のキー（`""`）は、書けず、パスで指定できません。
* IEC 61131-10 XML生成コマンド: `jiecc ./src/json/json.iec -I./src -o ./src/json/json.xml -t omron`

### [linalg](./src/linalg)

行列中心の線形代数ライブラリです。

IEC 61131-10 XML生成コマンド: `jiecc ./src/linalg/linalg.iec -I./src -o ./src/linalg/linalg.xml -t omron`

* **行列演算**
  * [Matrix_add](./src/linalg/matrix/arithmetic.iec) / [Matrix_sub](./src/linalg/matrix/arithmetic.iec) / [Matrix_scale](./src/linalg/matrix/arithmetic.iec): 加減算・スカラー倍
  * [Matrix_multiply](./src/linalg/matrix/arithmetic.iec): 行列乗算
  * [Matrix_transpose](./src/linalg/matrix/arithmetic.iec): 転置
  * [Matrix_vector_multiply](./src/linalg/matrix/arithmetic.iec): 行列とベクトルの乗算
  * [Matrix_inverse](./src/linalg/matrix/inverse.iec): 逆行列
  * [Matrix_determinant](./src/linalg/matrix/properties.iec) / [Matrix_trace](./src/linalg/matrix/properties.iec) / [Matrix_rank](./src/linalg/matrix/properties.iec): 行列式・トレース・ランク
  * [Matrix_norm_frobenius](./src/linalg/matrix/properties.iec) / [Matrix_norm_spectral](./src/linalg/matrix/properties.iec) / [Matrix_norm_l1](./src/linalg/matrix/properties.iec) / [Matrix_norm_linf](./src/linalg/matrix/properties.iec): 行列ノルム（`Matrix_norm_spectral` は、行数と列数の小さい方が 32 以下の行列）
* **分解**
  * [Matrix_lu_decompose](./src/linalg/decomposition/lu.iec): LU分解
  * [Matrix_qr_decompose](./src/linalg/decomposition/qr.iec): QR分解
  * [Matrix_cholesky_decompose](./src/linalg/decomposition/cholesky.iec): コレスキー分解
  * [Matrix_svd_decompose](./src/linalg/decomposition/svd.iec): 特異値分解（SVD）
* **固有値問題**
  * [Matrix_eigenvalue_compute](./src/linalg/eigenvalue/eigenvalue.iec): 固有値計算（対称行列。対称でない行列はエラー）
  * [Matrix_eigenvector_compute](./src/linalg/eigenvalue/eigenvector.iec): 固有ベクトル計算
* **連立方程式**
  * [Matrix_solve_gaussian](./src/linalg/solve/gaussian.iec): ガウス消去法
  * [Matrix_solve_iterative](./src/linalg/solve/iterative.iec): 反復法
  * [Matrix_solve_least_squares](./src/linalg/solve/least_squares.iec): 最小二乗法
* **座標変換**
  * [Matrix_rotation_2d](./src/linalg/transform/rotation.iec) / [Matrix_rotation_z](./src/linalg/transform/rotation.iec): 回転
  * [Matrix_scaling_2d](./src/linalg/transform/scaling.iec) / [Matrix_scaling_3d](./src/linalg/transform/scaling.iec): 拡大縮小
  * [Matrix_translation_2d](./src/linalg/transform/translation.iec) / [Matrix_translation_3d](./src/linalg/transform/translation.iec): 並進

### [math](./src/math)

数学関数ライブラリです。

| 関数 | 説明 | XML生成コマンド |
|---|---|---|
| [Math_floor](./src/math/floor.iec) | 床関数（floor） | `jiecc ./src/math/floor.iec -I./src -o ./src/math/floor.xml -t omron` |
| [Math_atan2](./src/math/atan2.iec) | 2引数アークタンジェント | `jiecc ./src/math/atan2.iec -I./src -o ./src/math/atan2.xml -t omron` |
| [Math_ceil](./src/math/ceil.iec) | 天井関数（ceil） | `jiecc ./src/math/ceil.iec -I./src -o ./src/math/ceil.xml -t omron` |
| [Math_trunc](./src/math/trunc.iec) | 0 方向への切り捨て | `jiecc ./src/math/trunc.iec -I./src -o ./src/math/trunc.xml -t omron` |
| [Math_round](./src/math/round.iec) | 四捨五入（0.5 は 0 から遠い方へ） | `jiecc ./src/math/round.iec -I./src -o ./src/math/round.xml -t omron` |
| [Math_roundHalfEven](./src/math/round_half_even.iec) | 偶数丸め（0.5 ちょうどは偶数の方へ） | `jiecc ./src/math/round_half_even.iec -I./src -o ./src/math/round_half_even.xml -t omron` |
| [Math_roundTo](./src/math/round_to.iec) | 小数点以下 digits 桁への四捨五入（digits は -15〜15） | `jiecc ./src/math/round_to.iec -I./src -o ./src/math/round_to.xml -t omron` |
| [Math_clamp](./src/math/clamp.iec) | 値を下限と上限の範囲に収める | `jiecc ./src/math/clamp.iec -I./src -o ./src/math/clamp.xml -t omron` |
| [Math_lerp](./src/math/lerp.iec) | 線形補間 | `jiecc ./src/math/lerp.iec -I./src -o ./src/math/lerp.xml -t omron` |
| [Math_sign](./src/math/sign.iec) | 符号（-1.0 / 0.0 / 1.0） | `jiecc ./src/math/sign.iec -I./src -o ./src/math/sign.xml -t omron` |
| [Math_hypot](./src/math/hypot.iec) | `sqrt(x^2 + y^2)`（桁あふれしない） | `jiecc ./src/math/hypot.iec -I./src -o ./src/math/hypot.xml -t omron` |
| [Math_fmod](./src/math/fmod.iec) | 浮動小数点の剰余（C の `fmod` と同じ値） | `jiecc ./src/math/fmod.iec -I./src -o ./src/math/fmod.xml -t omron` |
| [Math_gcd](./src/math/gcd.iec) | 最大公約数（lint） | `jiecc ./src/math/gcd.iec -I./src -o ./src/math/gcd.xml -t omron` |
| [Math_lcm](./src/math/lcm.iec) | 最小公倍数（lint） | `jiecc ./src/math/lcm.iec -I./src -o ./src/math/lcm.xml -t omron` |
| [Math_isClose](./src/math/is_close.iec) | 2 つの値が近いか（Python の `math.isclose` と同じ判定） | `jiecc ./src/math/is_close.iec -I./src -o ./src/math/is_close.xml -t omron` |

- NaN と無限大を渡したときの結果は未定義です（環境によって、NaN や無限大を同じ方法で作れないため）。
- `Math_roundTo` は 2 進数で計算するので、2 進数で正確に表せない値は、見た目の 10 進数どおりには丸まりません（例: `Math_roundTo(1.015, 2)` は `1.015` が実際には `1.01499999999999990...` なので `1.01`）。
- NJ/NX シリーズには、役割が重なる標準命令があります。`Round`・`TRUNC`・`RoundUp`（整数を返す。これらの関数は `lreal` を返し、整数の範囲を超える値でも使える）、`FMod` です。omron でしか使わない場合は、標準命令も検討してください。これらの関数は、ベンダーをまたいで同じ書き方で使えます。

### [random](./src/random)

乱数生成ライブラリです。FA用途に必要なアルゴリズムと統計分布を提供します。

* **Mersenne Twister**（[mersenne_twister.iec](./src/random/mersenne_twister.iec)）
  * 高速かつ超長周期（2^19937-1）の疑似乱数生成アルゴリズム。[Python言語のrandomモジュール](https://docs.python.org/ja/3.12/library/random.html)でも採用されています。
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/random/mersenne_twister.iec -I./src -o ./src/random/mersenne_twister.xml -t omron`
* **Xorshift32**（[xorshift32.iec](./src/random/xorshift32.iec)）
  * 軽量で高速な疑似乱数生成アルゴリズム。
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/random/xorshift32.iec -I./src -o ./src/random/xorshift32.xml -t omron`
* **LCG**（線形合同法）（[lcg.iec](./src/random/lcg.iec)）
  * 資源制約のある組込みPLCに適した超軽量決定論的乱数生成アルゴリズム。
  * 式: `state := 1664525 * state + 1013904223`（Numerical Recipes標準パラメータ）
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/random/lcg.iec -I./src -o ./src/random/lcg.xml -t omron`
* **LFSR32**（Galois 線形帰還シフトレジスタ）（[lfsr32.iec](./src/random/lfsr32.iec)）
  * PRBSテストパターン生成・基板試験（ICT/ATE）・シリアル通信スクランブル・BISTに適した32ビットGalois LFSR。
  * 多項式 `0xB4BCD35C`（デフォルト）で周期 2^32 − 1 の最大長系列を生成。
  * IEC 61131-10 XML生成コマンド: `jiecc ./src/random/lfsr32.iec -I./src -o ./src/random/lfsr32.xml -t omron`

**API 対応表**（○: あり、-: なし、※: Keyence除く）

| 関数 | 戻り値 | MersenneTwister | Xorshift32 | LCG | LFSR32 |
|---|---|:---:|:---:|:---:|:---:|
| `nextBool()` | bool | ○ | ○ | ○ | ○ |
| `nextByte()` | byte | - | - | - | ○ |
| `nextUint32()` | udint | ○ | ○ | ○ | ○ |
| `nextUint64()` | ulint | ○※ | ○※ | - | - |
| `nextFloat()` | real | ○ | ○ | ○ | - |
| `nextDouble()` | lreal | ○ | ○ | ○ | - |
| `nextIntInRange(min_val, max_val)` | dint | ○ | ○ | ○ | ○ |
| `nextRealInRange(min_val, max_val)` | lreal | ○ | ○ | ○ | - |
| `nextBernoulli(prob)` | bool | ○ | ○ | ○ | - |
| `nextGaussian(mean, sigma)` | lreal | ○ | ○ | - | - |
| `nextExponential(lambda)` | lreal | ○ | ○ | - | - |
| `nextPoisson(lambda)` | dint | ○ | ○ | - | - |

**統計分布関数**（Mersenne Twister・Xorshift32）

| 関数 | 用途 | 実装 |
|---|---|---|
| `nextGaussian(mean, sigma)` | SPC・工程変動シミュレーション | Box-Muller変換 |
| `nextExponential(lambda)` | 故障間隔（MTBF）シミュレーション | 逆CDF: `-LN(U)/lambda` |
| `nextPoisson(lambda)` | 不良数・イベント到着モデル | Knuthのアルゴリズム（`0 < lambda <= 500`。1 回に約 `lambda + 1` 個の乱数を使う） |

### [signal](./src/signal)

信号処理（フィルタ・比較）のライブラリです。状態を持つものはファンクションブロックで、周期に依存するものは周期（秒）を引数 `sample_time` で受け取ります。引数の誤りは `eno := false` で知らせ、ファンクションブロックは前回の出力と状態を保ちます。入力 `reset` が真のとき、状態を初期値に戻します。

| POU | 種類 | 説明 |
|---|---|---|
| `Signal_deadband` | 関数 | 不感帯（範囲内は 0、範囲外は近い方の境界からの差）。NJ/NX の `Band` と同じ出力 |
| `Signal_lowPass` | ファンクションブロック | 一次遅れ（`alpha = sample_time / (time_constant + sample_time)`） |
| `Signal_rateLimiter` | ファンクションブロック | 変化率の上限（上昇・下降を別に指定） |
| `Signal_hysteresis` | ファンクションブロック | オン・オフの閾値を別に持つ比較 |
| `Signal_movingAverage_<名前>` | テンプレート（[moving_average_template.iec](./src/signal/moving_average_template.iec)） | 単純移動平均。容量はマクロ `SignalMovingAverageCapacity` |
| `Signal_median_<名前>` | テンプレート（[median_template.iec](./src/signal/median_template.iec)） | メディアンフィルタ。容量はマクロ `SignalMedianCapacity`（奇数） |

* IEC 61131-10 XML生成コマンド: `jiecc ./src/signal/signal.iec -I./src -o ./src/signal/signal.xml -t omron`
* テンプレートの使い方は、[samples/moving_average](./samples/moving_average) を参照してください。

### [stats](./src/stats)

統計ライブラリです。

IEC 61131-10 XML生成コマンド: `jiecc ./src/stats/stats.iec -I./src -o ./src/stats/stats.xml -t omron`

* **基本統計**（[stats.iec](./src/stats/stats.iec)）
  * `sampleSize`: サンプルサイズ
  * `sum` / `mean` / `median`: 基本集計
  * `variance` / `sampleVariance` / `standardDeviation` / `standardError`: 分散・標準偏差・標準誤差
  * `skewness` / `kurtosis`: 形状統計量
  * `geometricMean` / `harmonicMean` / `coefficientOfVariation`: 各種平均・変動係数
* **記述統計**（[descriptive/](./src/stats/descriptive)）
  * [arithmetic_mean](./src/stats/descriptive/arithmetic_mean.iec): 算術平均
  * [mean](./src/stats/descriptive/mean.iec) / [median](./src/stats/descriptive/median.iec) / [mode](./src/stats/descriptive/mode.iec): 平均・中央値・最頻値
  * [variance](./src/stats/descriptive/variance.iec) / [stddev](./src/stats/descriptive/stddev.iec): 分散・標準偏差
  * [skewness](./src/stats/descriptive/skewness.iec) / [kurtosis](./src/stats/descriptive/kurtosis.iec): 歪度・尖度
  * [correlation](./src/stats/descriptive/correlation.iec) / [covariance](./src/stats/descriptive/covariance.iec): 相関係数・共分散
  * [quantiles](./src/stats/descriptive/quantiles.iec): 分位数
* **確率分布**（[distributions/](./src/stats/distributions)）
  * 連続分布: [normal](./src/stats/distributions/continuous/normal.iec) / [student_t](./src/stats/distributions/continuous/student_t.iec) / [chi_square](./src/stats/distributions/continuous/chi_square.iec) / [exponential](./src/stats/distributions/continuous/exponential.iec) / [uniform](./src/stats/distributions/continuous/uniform.iec)
  * 離散分布: [binomial](./src/stats/distributions/discrete/binomial.iec) / [poisson](./src/stats/distributions/discrete/poisson.iec)
  * 特殊関数: `Stats_erf` / `Stats_erfc` / `Stats_gamma` / `Stats_lgamma` / `Stats_gammainc` / `Stats_gammaincc` / `Stats_beta` / `Stats_beta_incomplete`（[special_functions.iec](./src/stats/distributions/core/special_functions.iec)）
* **推論**（[inference/](./src/stats/inference)）
  * [t_tests](./src/stats/inference/tests/t_tests.iec): t検定
  * [chi_square_tests](./src/stats/inference/tests/chi_square_tests.iec): カイ二乗検定
  * [normality_tests](./src/stats/inference/tests/normality_tests.iec): 正規性検定
  * [nonparametric_tests](./src/stats/inference/tests/nonparametric_tests.iec): ノンパラメトリック検定
  * [confidence_intervals](./src/stats/inference/estimation/confidence_intervals.iec): 信頼区間推定
  * [effect_size](./src/stats/inference/effect_size/effect_size.iec): 効果量
* **回帰・モーメント・数列**
  * [linear_regression](./src/stats/regression/linear_regression.iec) / [correlation_tests](./src/stats/regression/correlation_tests.iec): 線形回帰・相関検定
  * [raw_moments](./src/stats/moments/raw_moments.iec) / [central_moments](./src/stats/moments/central_moments.iec) / [standardized_moments](./src/stats/moments/standardized_moments.iec): モーメント
  * [sort_select](./src/stats/sequences/sort_select.iec) / [rank](./src/stats/sequences/rank.iec) / [quantile](./src/stats/sequences/quantile.iec) / [accumulate](./src/stats/sequences/accumulate.iec): ソート・順位・分位点・累積

### [string_lib](./src/string_lib)

基本的な文字列操作ライブラリです。JavaScriptやPythonライクなAPIを提供します。

IEC 61131-10 XML生成コマンド: `jiecc ./src/string_lib/string_lib.iec -I./src -o ./src/string_lib/string_lib.xml -t omron`

> IEC 61131-3では文字のインデックスが1始まりですが、本ライブラリは0始まりに統一しています。例: `String_indexOf('abcde', 'cd')` → `2`。ASCII範囲外の文字の操作には制限があります。

* **インデックス・長さ・取得**（[string_lib.iec](./src/string_lib/string_lib.iec)）
  * `String_length`: 文字列長を取得
  * `String_at` / `String_charAt`: 指定位置の文字を取得
  * `String_empty`: 空文字判定
  * `String_asciiCharCodeAt`: 指定位置のASCIIコード取得
  * `String_fromAsciiCharCode1`: ASCIIコードから文字生成
* **大文字小文字・比較・ハッシュ**
  * `String_lower` / `String_upper`: 大文字小文字変換
  * `String_equals` / `String_equalsAsciiIgnoreCase`: 等価比較
  * `String_hash` / `String_hashAsciiIgnoreCase`: ハッシュ値生成
* **検索・判定**
  * `String_startswith` / `String_endswith`: 前方/後方一致判定
  * `String_indexOf` / `String_lastIndexOf`: 位置検索
  * `String_includes`: 部分文字列を含むか判定
* **編集・整形**
  * `String_remove`: 部分削除
  * `String_reverse`: 逆順化
  * `String_substring`: 部分文字列抽出
  * `String_trim` / `String_ltrim` / `String_rtrim`: 空白除去
  * `String_repeat`: 文字列の繰り返し
  * `String_padStart` / `String_padEnd`: 桁埋め
* **分割・結合・置換**
  * `String_split`: 区切り文字で分割
  * `String_join`: 文字列配列を結合
  * `String_substitute`: 文字列置換

### [vector](./src/vector)

ベクトル演算ライブラリです。

IEC 61131-10 XML生成コマンド: `jiecc ./src/vector/vector.iec -I./src -o ./src/vector/vector.xml -t omron`

* **生成・基本演算**（[constructors.iec](./src/vector/constructors.iec) / [arithmetic.iec](./src/vector/arithmetic.iec)）
  * `Vector_zeros` / `Vector_ones` / `Vector_from_iterable`: 生成
  * `Vector_add` / `Vector_sub` / `Vector_scale`: 加減算・スカラー倍
  * `Vector_dot`: 内積
  * `Vector_negate` / `Vector_elementwise_mul` / `Vector_elementwise_div`: 要素演算
  * `Vector_linear_combination` / `Vector_equal`: 線形結合・比較
* **外積・幾何**（[dot.iec](./src/vector/dot.iec)）
  * `Vector_cross_product` / `Vector_cross_product_magnitude` / `Vector_cross_product_unit`: 外積
  * `Vector_scalar_triple_product` / `Vector_vector_triple_product`: 三重積
  * `Vector_angle_from_cross_product` / `Vector_is_parallel` / `Vector_is_orthogonal`: 角度・平行/直交判定
* **ノルム・距離**（[norms.iec](./src/vector/norms.iec)）
  * `Vector_norm_l1` / `Vector_norm_l2` / `Vector_norm_linf` / `Vector_norm_lp`: ノルム
  * `Vector_normalize_l2`: 正規化
  * `Vector_distance_l1` / `Vector_distance_l2` / `Vector_distance_linf`: 距離
  * `Vector_is_unit`: 単位ベクトル判定
* **ユーティリティ**（[utils.iec](./src/vector/utils.iec)）
  * `Vector_utils_is_regular` / `Vector_utils_is_zero`: 補助関数

## 利用例（samples）

[samples/](./samples) に、ライブラリの使い方を示すプログラムがあります。各ディレクトリの README.md に、目的・XML の生成コマンド・Sysmac Studio での使い方があります。CI は、すべての例をコンパイルし、規約を検査します。

| 例 | 内容 |
|---|---|
| [hashmap_string_to_dint](./samples/hashmap_string_to_dint) | ハッシュマップのテンプレートの具体化（文字列のキーから dint の値）。部品の名前ごとの数を数える |
| [ringbuffer_recent_values](./samples/ringbuffer_recent_values) | リングバッファで直近 10 個の測定値を保持し、平均を出す |
| [random_process_variation](./samples/random_process_variation) | Mersenne Twister の正規分布で、工程の値の変動を模擬する |
| [moving_average](./samples/moving_average) | 移動平均・メディアンフィルタ・一次遅れで、測定値をなめらかにする |
| [pid_loop](./samples/pid_loop) | PID 制御（`Control_pid`）とランプ（`Control_ramp`）で、模擬した一次遅れの対象を制御する |
| [modbus_crc](./samples/modbus_crc) | CRC-16/MODBUS で、Modbus RTU の電文に CRC を付け、応答の CRC を確かめる |
| [fft_vibration](./samples/fft_vibration) | 模擬した振動に Hann 窓を掛けて実数の FFT をし、振幅スペクトルからピークの周波数と振幅を求める |

## JiecLib開発者向け

JiecLibのテスト（`test/`）は [JiecUnit](https://github.com/yunos0987/jiecunit) に依存しています（ライブラリ `src/` は依存しません）。外部依存の管理に Git submodule を使用します。

### サブモジュール含むリポジトリのクローン方法

```
$ git clone https://github.com/yunos0987/jieclib.git
$ cd jieclib
$ git submodule update --init --recursive
```

サブモジュールをupdateするには:

```
$ cd jieclib
$ git submodule update --remote
```

### JiecLibのテスト方法

単体テストに [JiecUnit](https://github.com/yunos0987/jiecunit) を使用します。テストコードは [jieclib/test](./test) ディレクトリに含まれます。

すべてのライブラリとテストのコンパイル、および jier（`jiecc --run`）によるテストの実行は、次のコマンドで一度に行えます。Python 3 が必要です。最後に `All checks passed.` と表示されれば成功です。

```
$ cd jieclib
$ python scripts/run_tests.py
```

jiecc は、`--jiecc PATH`、環境変数 `JIECC`、`PATH` 上の `jiecc` の順に探します。コーディング規約の検査は `python scripts/lint.py` で行えます（jiecc は不要です）。名前と型の規則は、`python scripts/run_tests.py --compile-only --output-dir out` でコンパイルした後に、`python scripts/lint.py --xml-dir out` で検査します。オプションの詳細、コーディング規約、貢献の流れは [CONTRIBUTING.md](./CONTRIBUTING.md) を参照してください。

PLCメーカーのツールでテストを実行する場合は、次の手順に従います。

1. 次のコマンドを実行します。事前に [jiecc.exe](https://www.graviness.com/iec_61131-3/jiecc.html#Header.Jiecc%E3%81%AE%E3%83%80%E3%82%A6%E3%83%B3%E3%83%AD%E3%83%BC%E3%83%89%E3%81%A8%E5%AE%9F%E8%A1%8C%E6%96%B9%E6%B3%95) を jieclib ディレクトリ直下におくか、jiecc があるディレクトリへパスを通しておいてください。

```
$ cd jieclib
$ jiecc ./test/string_lib/test_string_lib.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/string_lib/test_string_lib.xml -t omron
```

`./test/string_lib/test_string_lib.xml` が生成されます。

2. [オムロン社製Sysmac Studioの場合の単体テストサンプルの実行方法](https://github.com/yunos0987/jiecunit#%E3%82%AA%E3%83%A0%E3%83%AD%E3%83%B3%E7%A4%BE%E8%A3%BDsysmac-studio%E3%81%AE%E5%A0%B4%E5%90%88%E3%81%AE%E5%8D%98%E4%BD%93%E3%83%86%E3%82%B9%E3%83%88%E3%82%B5%E3%83%B3%E3%83%97%E3%83%AB%E3%81%AE%E5%AE%9F%E8%A1%8C%E6%96%B9%E6%B3%95)の手順2以降を実行します。

## ライセンス

このプロジェクトはMIT Licenseの下でライセンスされています。詳細は[LICENSE](./LICENSE)ファイルを参照してください。
