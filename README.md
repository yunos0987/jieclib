# JiecLib

## 目次

- [概要](#概要)
- [対応ターゲット](#対応ターゲット)
- [必要環境](#必要環境)
- [Sysmac Studio でライブラリを取り込む方法](#sysmac-studio-でライブラリを取り込む方法)
  - [Releases の zip を使う](#releases-の-zip-を使う)
  - [Jiecc で XML を作る](#jiecc-で-xml-を作る)
  - [テンプレートを使う](#テンプレートを使う)
- [JiecLib に含まれるライブラリ](#jieclib-に含まれるライブラリ)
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
- [JiecLib 開発者向け](#jieclib-開発者向け)
  - [サブモジュールを含むリポジトリのクローン](#サブモジュールを含むリポジトリのクローン)
  - [JiecLib のテスト方法](#jieclib-のテスト方法)
- [ライセンス](#ライセンス)

## 概要

JiecLib は、<a href="https://www.graviness.com/iec_61131-3/">IEC 61131-3 ST 言語</a>のライブラリです。

テスト対象の POU のソースコードと単体テストのコードが、IEC 61131-3 ST 言語を拡張したテキスト形式で完結しているので、すべてを Git で構成管理できます。使う IDE によっては、生成 AI を活用した IEC 61131-3 のプログラミングもできます。

テキスト形式のコードを PLC メーカーのツールで取り込める形式に変換するために、[IEC 61131-3 ⇄ IEC 61131-10 変換ソフトウェア Jiecc](https://www.graviness.com/iec_61131-3/jiecc.html) を使います。

主な対象は、オムロン社製の [Sysmac Studio](https://www.fa.omron.co.jp/products/family/3077/download/software.html)（[IEC 61131-10 XML](https://plcopen.org/sites/default/files/downloads/iec_61131-10_preview.pdf) 対応）です。ライブラリごとに使えるターゲットは、[対応ターゲット](#対応ターゲット)を参照してください。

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

`sys`（`sys.iec`・`sys_conv.iec`・`sys_config.iec`）は、各ライブラリが include する共通の部品です（ターゲットごとの設定（`STRING_MAX_SIZE` など）、POU の前置きのマクロ、ターゲットによる型の違いを吸収するマクロ、最大の LREAL の `JIEC_LREAL_MAX`、`Console_*`）。単独で取り込むものではありません。`sys` は omron だけを宣言していますが、keyence を宣言したライブラリ（string_lib・random・container）が include して使うので、keyence のビルドにも入ります。その確認は、それらのライブラリの L4 で行います。`sys` を変更した Pull Request は、L4 の欄も求められます（`scripts/check_pr_body.py` が include をたどります）。

- 三菱電機（mitsubishi）には対応しません。`src/sys.iec` などに三菱電機向けの分岐がありますが、完全ではありません（関数の `var_in_out` の扱いなど）。
- CODESYS（codesys）は、`src/sys_config.iec` に分岐がありますが、宣言したライブラリはありません。

## 必要環境

- [Jiecc 9.6.0 以降](https://www.graviness.com/iec_61131-3/jiecc.html#Header.Jiecc%E3%81%AE%E3%83%80%E3%82%A6%E3%83%B3%E3%83%AD%E3%83%BC%E3%83%89%E3%81%A8%E5%AE%9F%E8%A1%8C%E6%96%B9%E6%B3%95)
  - IEC 61131-3 のテキストを IEC 61131-10 XML に変換する、コマンドラインの無料のソフトウェアです。
  - JiecLib のテスト（`test/`。JiecUnit v9.0.0 を使います）の実行にも、Jiecc 9.6.0 以降を使います。
  - Jiecc 9.6.0 未満では、`{#error}` でコンパイルを止めます。
  - jiepp 1.8.0 を同梱する Jiecc 9.14.0 と、jiepp 1.10.0 を同梱する Jiecc 9.16.0（Windows）で、`python scripts/run_tests.py` のすべての検査が通ることを確認しています。Jiecc 9.6.0、9.8.0、9.10.0 は JiecLib 9.0.0 まで確認した版で、10.0.0 では確認していません。
  - [Releases の zip](#releases-の-zip-を使う) を使うときは要りません。
- [Sysmac Studio](https://www.fa.omron.co.jp/products/family/3077/download/software.html)
  - 同梱のシミュレータでテストできます。必要に応じて PLC 本体も入手してください。

## Sysmac Studio でライブラリを取り込む方法

XML を Sysmac Studio の IEC 61131-10 のインポート機能 [ ツール | IEC 61131-10 XML | インポート ] で取り込みます。XML は、Releases の zip から取り出すか、Jiecc で作ります。

### Releases の zip を使う

GitHub の [Releases](https://github.com/yunos0987/jieclib/releases) から、ターゲットごとの zip（`jieclib-X.Y.Z-omron.zip` など。5.0.0 以降）をダウンロードし、中の XML（例: `string_lib/string_lib.xml`）を取り込みます。Jiecc は要りません。

- 各 XML は、そのライブラリが include するファイルの POU（`sys.iec` の `Console_*` など）も含みます。複数の XML を 1 つのプロジェクトに取り込むと、同じ POU が重なります。すでにある POU は、取り込みを省くか上書きしてください。
- テンプレートは zip に入っていません（マクロを選んで、Jiecc で具体化します。[テンプレートを使う](#テンプレートを使う)）。

### Jiecc で XML を作る

[string_lib](./src/string_lib/string_lib.iec) を例として示します。

1. JiecLib のリポジトリをクローンします。

   ```
   $ git clone https://github.com/yunos0987/jieclib.git
   $ cd jieclib
   ```

   サブモジュール（[JiecUnit](https://github.com/yunos0987/jiecunit)）は、`test/` のテストが使います。ライブラリ（`src/`）の XML を作るだけなら、初期化は要りません（テストもするときは [サブモジュールを含むリポジトリのクローン](#サブモジュールを含むリポジトリのクローン)）。

2. 次のコマンドを実行します。事前に [jiecc.exe](https://www.graviness.com/iec_61131-3/jiecc.html#Header.Jiecc%E3%81%AE%E3%83%80%E3%82%A6%E3%83%B3%E3%83%AD%E3%83%BC%E3%83%89%E3%81%A8%E5%AE%9F%E8%A1%8C%E6%96%B9%E6%B3%95) を jieclib ディレクトリの直下に置くか、jiecc があるディレクトリにパスを通しておいてください。

   ```
   $ jiecc ./src/string_lib/string_lib.iec -I./src -o ./src/string_lib/string_lib.xml -t omron
   ```

   `./src/string_lib/string_lib.xml` が出力されます。XML を作るコマンドはライブラリごとに違います。各ライブラリの節と、各 `.iec` の先頭のコメントに書いてあります。

3. 出力された `./src/string_lib/string_lib.xml` を、Sysmac Studio の [ ツール | IEC 61131-10 XML | インポート ] で取り込みます。

   ![string_lib.xml を取り込んだ後の画面](./docs/screen_stringlib_import_completed.png)

   [string_lib](./src/string_lib/string_lib.iec) に含まれる POU（`String_charAt`、`String_lower` など）が取り込まれます。

### テンプレートを使う

テンプレート（container、signal の移動平均など）は、型・容量などをマクロで決めてから include し、Jiecc で具体化します。具体化の仕方と、プログラムからの使い方は、[利用例（samples）](#利用例samples) を参照してください。

## JiecLib に含まれるライブラリ

各 POU の引数・型・既定値・エラーの条件は、[API リファレンス（docs/api）](./docs/api/README.md)（英語。ソースの doc プラグマから生成）にあります。この節は、使い方と例を説明します。

各節は、次の順に書いています。

1. ライブラリの説明（取り込む `.iec` へのリンク、誤りの知らせ方など）
2. IEC 61131-10 XML の生成コマンド（ファイルごとに取り込むライブラリは、`<ファイル>` を表のファイル名に置き換えます）
3. POU の表
4. 補足と、利用例へのリンク

誤りは `eno` で知らせます。**`eno` が偽のときは、戻り値と出力を使わないでください。** Sysmac Studio（オムロン）は、`eno` が偽の呼び出しの戻り値と出力を、呼び出し側の変数に書き込みません（変数は呼び出す前の値のままです）。先に `eno` を確かめてください。

### [array](./src/array)

基本的な配列操作のライブラリです（[array.iec](./src/array/array.iec)）。各 POU は `lreal` 版と `dint` 版があります（表の `<型>` は `lreal` か `dint`。例: `Array_copy_lreal`）。

IEC 61131-10 XML生成コマンド: `jiecc ./src/array/array.iec -I./src -o ./src/array/array.xml -t omron`

| ファイル | POU | 説明 |
|---|---|---|
| [isregular.iec](./src/array/isregular.iec) | `Array_isRegular_<型>` | 1 次元配列が正規配列か判定する |
| | `Array_isRegular2d_x_<型>` | 2 次元配列の次元ごとに、正規配列か判定する |
| | `Array_isRegular2d_<型>` | 2 次元配列が正規配列か判定する |
| [copy.iec](./src/array/copy.iec) | `Array_copy_<型>` | 全要素をコピーする |
| | `Array_copy_x_<型>` | 範囲を指定してコピーする |
| [fill.iec](./src/array/fill.iec) | `Array_fill_<型>` | 全要素を指定した値で埋める |
| [reverse.iec](./src/array/reverse.iec) | `Array_reverse_<型>` | 配列をその場で逆順にする |
| [rotate.iec](./src/array/rotate.iec) | `Array_rotate_<型>` | 配列をその場で回転する（正の shift で左回転、負で右回転） |
| [search.iec](./src/array/search.iec) | `Array_index_of_<型>` | 値が最初に出てくるインデックスを返す（見つからなければ -1） |
| | `Array_last_index_of_<型>` | 値が最後に出てくるインデックスを返す（見つからなければ -1） |
| | `Array_contains_<型>` | 値が含まれるか判定する |
| | `Array_is_sorted_<型>` | 昇順に並んでいるか判定する（等しい値が隣り合ってよい） |
| | `Array_binary_search_<型>` | 昇順に並んだ配列を二分探索する。値以上の最初の要素のインデックスを返す（見つかれば最初に出てくる位置、見つからなければ順序を保って挿入できる位置。すべての要素が値より小さければ上限 + 1）。見つかったかは出力 `found` で返す。配列が昇順かは確かめない |
| [aggregate.iec](./src/array/aggregate.iec) | `Array_min_<型>`・`Array_max_<型>` | 最小値・最大値を返す |
| | `Array_min_index_<型>`・`Array_max_index_<型>` | 最小値・最大値のインデックスを返す |
| [equivalence.iec](./src/array/equivalence.iec) | `Array_equals_<型>` | 2 つの配列が等しいか判定する |
| [sort.iec](./src/array/sort.iec) | `Array_bubblesort_<型>`・`Array_mergesort_<型>`・`Array_quicksort_<型>` | バブルソート・マージソート・クイックソート |
| | `Array_bubblesort_n_<型>`・`Array_mergesort_n_<型>`・`Array_quicksort_n_<型>` | 先頭の n 個だけを並べる |

### [bitset](./src/bitset)

32 ビットの整数（`DWORD`）をビットの集合として扱うライブラリです（[bitset.iec](./src/bitset/bitset.iec)）。個々のビットの設定・取得から、ビットフィールドの抽出・挿入まで扱います。

IEC 61131-10 XML生成コマンド: `jiecc ./src/bitset/bitset.iec -I./src -o ./src/bitset/bitset.xml -t omron`

| POU | 説明 |
|---|---|
| `bitset_set` | 指定したビットを 1 にする |
| `bitset_clear` | 指定したビットを 0 にする |
| `bitset_test` | 指定したビットが 1 か判定する |
| `bitset_toggle` | 指定したビットを反転する |
| `bitset_popcount` | 1 のビットの数を返す |
| `bitset_ffs` | 最下位の 1 のビットの位置を返す（なければ -1） |
| `bitset_ffc` | 最下位の 0 のビットの位置を返す（なければ -1） |
| `bitset_extract` | ビットフィールド [pos, pos+width-1] を右詰めで取り出す |
| `bitset_insert` | 右詰めの値をビットフィールド [pos, pos+width-1] に埋め込む |

### [bytes](./src/bytes)

バイト列への詰め込み・取り出しと、エンディアンの入れ替えのライブラリです（[bytes.iec](./src/bytes/bytes.iec)）。通信の生データ（ソケット、Modbus のレジスタなど）と、PLC の変数の型との変換に使います。範囲外の読み書きは `eno := false` で知らせます。

IEC 61131-10 XML生成コマンド: `jiecc ./src/bytes/bytes.iec -I./src -o ./src/bytes/bytes.xml -t omron`

| POU | 説明 |
|---|---|
| `Bytes_swapWord`・`Bytes_swapDword`・`Bytes_swapLword` | バイトの順を逆にする |
| `Bytes_get<T>`（T は `Word`・`Dword`・`Lword`・`Int`・`Uint`・`Dint`・`Udint`・`Lint`・`Ulint`・`Real`・`Lreal`） | バイト配列の `offset`（配列の下限からの位置）から値を読む。`big_endian`（既定 TRUE）で順序を選ぶ |
| `Bytes_put<T>`（同じ 11 個） | バイト配列の `offset` に値を書き、書き終えた次の `offset` を返す（続けて詰め込める） |
| `Bytes_getReg<T>`（T は `Dint`・`Udint`・`Real`・`Lint`・`Lreal`） | Modbus のレジスタ（WORD の配列）の 2 個（64 ビットは 4 個）から値を読む。既定は上位のワードが先（ABCD）。`swap_words` でワードの順を逆に（CDAB）、`swap_bytes` で各ワードのバイトの順を逆に（BADC）、両方で DCBA |
| `Bytes_putReg<T>`（同じ 5 個） | レジスタに値を書き、書き終えた次の `index` を返す |

- REAL・LREAL とビット列の変換は、標準の `real_to_dword` などを使わず、四則演算で IEEE 754 の形を組み立てます（ターゲットによって、ビットをそのまま移すか、数値として変換するかが違うため）。負の整数も、2 の補数を演算で組み立てます。
- -0.0 は +0.0 として書きます。NaN・無限大は書けます（NaN は `16#7FC00000` など）が、読み取りでは、指数がすべて 1 のビット列（無限大・NaN）をエラーにします（演算で作ると例外になる PLC があるため）。

### [compress](./src/compress)

データ圧縮のライブラリです。ファイルごとに取り込みます。入力の配列を `dat`、出力の配列を `dst` という名前の `var_in_out` の引数で渡し、戻り値は `dst` に書き込んだバイト数（`dint`）です。

IEC 61131-10 XML生成コマンド: `jiecc ./src/compress/<ファイル>.iec -I./src -o ./src/compress/<ファイル>.xml -t omron`

| ファイル | POU | 説明 |
|---|---|---|
| [rle.iec](./src/compress/rle.iec) | `rle_encode`・`rle_decode` | RLE（PackBits のランレングス符号化）。`offset`・`length` で入力の範囲、`dst_offset` で出力先の位置を指定できる |
| [huffman.iec](./src/compress/huffman.iec) | `huffman_encode`・`huffman_decode` | 動的ハフマン符号化。`offset`・`length` で入力の範囲を指定できる |

- Huffman の出力の形式は、先頭 4 バイト（元のデータの長さ、big-endian）、256 バイト（符号長の表）、ビットストリーム（MSB ファースト）の順です。

### [container](./src/container)

テンプレートのコンテナのライブラリです（arraylist・linkedlist・dequeue・hashmap・orderedmap・linkedhashmap・hashset・orderedset・linkedhashset・stack・ringbuffer・priorityqueue）。

テンプレートだけなので、ライブラリの XML は作りません。各コンテナは、型・容量・比較の関数・ハッシュの関数などをマクロで指定してから include し、具体化します（[利用例（samples）](#利用例samples)）。POU の名前は `<種類>_<名前>_<関数>` です（例: マクロ `HashMapName` を `PartCount` にした hashmap の `init` は `HashMap_PartCount_init`。ringbuffer の `<名前>` は要素の型）。表には `<関数>` の部分を書いています。

テスト用 XML の生成コマンド（`<コンテナ>` はコンテナの名前）: `jiecc ./test/container/<コンテナ>/test_<コンテナ>.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/container/<コンテナ>/test_<コンテナ>.xml -t omron`

#### arraylist（[arraylist_template](./src/container/arraylist/arraylist_template.iec)）

固定長の配列による可変長のリストです。

| POU | 説明 |
|---|---|
| `init` | 初期化する |
| `len` | 要素数を返す |
| `empty` | 空か判定する |
| `clear` | 全要素を削除する |
| `append` | 末尾に追加する |
| `insert` | 指定した位置に挿入する |
| `set` | 指定した位置を更新する |
| `remove` | 指定した位置を削除する |
| `get` | 指定した位置を取得する |
| `contains` | 要素があるか判定する |
| `index` | 要素の位置を探す |
| `values` | 全要素を取得する |
| `copy` | コピーする |
| `equals` | 等しいか判定する |
| `hash` | ハッシュ値を計算する（`ArrayListElementHashFunction` を指定したとき） |

#### linkedlist（[linkedlist_template](./src/container/linkedlist/linkedlist_template.iec)）

双方向連結リストによる可変長のリストです。

| POU | 説明 |
|---|---|
| `init` | 初期化する |
| `len` | 要素数を返す |
| `empty` | 空か判定する |
| `clear` | 全要素を削除する |
| `append` | 末尾に追加する |
| `appendleft` | 先頭に追加する |
| `insert` | 指定した位置に挿入する |
| `pop` | 末尾を削除して取得する |
| `popleft` | 先頭を削除して取得する |
| `remove` | 指定した位置を削除する |
| `get` | 指定した位置を取得する |
| `set` | 指定した位置を更新する |
| `contains` | 要素があるか判定する |
| `index` | 要素の位置を探す |
| `values` | 全要素を取得する |
| `copy` | コピーする |
| `equals` | 等しいか判定する |
| `hash` | ハッシュ値を計算する（`LinkedListElementHashFunction` を指定したとき） |

#### dequeue（[dequeue_template](./src/container/dequeue/dequeue_template.iec)）

固定長のリングバッファによる両端キューです。`DequeueCapacity`（任意）で容量を指定します。

| POU | 説明 |
|---|---|
| `init` | 初期化する |
| `append` | 末尾に追加する |
| `appendleft` | 先頭に追加する |
| `pop` | 末尾を削除して取得する |
| `popleft` | 先頭を削除して取得する |
| `first` | 先頭の要素を参照する |
| `last` | 末尾の要素を参照する |
| `contains` | 要素があるか判定する |
| `elements` | 全要素を取得する |
| `len` | 要素数を返す |
| `clear` | 全要素を削除する |
| `empty` | 空か判定する |
| `equals` | 等しいか判定する |
| `hash` | ハッシュ値を計算する（`DequeueItemHashFunction` を指定したとき） |
| `copy` | コピーする |

#### hashmap（[hashmap_template](./src/container/hashmap/hashmap_template.iec)）

Robin Hood hashing による連想配列です。

| POU | 説明 |
|---|---|
| `init` | 初期化する |
| `upsert` | 挿入または更新する |
| `lookup` | キーを探して値を取得する |
| `delete` | キーを削除する |
| `contains` | キーがあるか判定する |
| `len` | 要素数を返す |
| `keys` | 全キーを取得する |
| `values` | 全値を取得する |
| `items` | 全キー・値の組を取得する |
| `equals` | 等しいか判定する |
| `hash` | ハッシュ値を計算する（`HashMapValueHashFunction` を指定したとき） |
| `empty` | 空か判定する |
| `clear` | 全要素を削除する |
| `copy` | コピーする |

生成例（string のキー、dint の値）:

```
{#define HashMapName mymap}
{#define HashMapCapacity 256}
{#define HashMapKeyType string[128]}
{#define HashMapKeyEqualsFunction String_equals}
{#define HashMapKeyHashFunction String_hash}
{#define HashMapValueType dint}
{#include <container/hashmap/hashmap_template.iec>}
```

#### orderedmap（[orderedmap_template](./src/container/orderedmap/orderedmap_template.iec)）

Robin Hood の HashMap と挿入順の配列で、順序を保つ連想配列です。

| POU | 説明 |
|---|---|
| `init` | 初期化する |
| `upsert` | 挿入または更新する |
| `lookup` | キーを探して値を取得する |
| `delete` | キーを削除する |
| `contains` | キーがあるか判定する |
| `len` | 要素数を返す |
| `keys` | 全キーを取得する（挿入順） |
| `values` | 全値を取得する（挿入順） |
| `items` | 全キー・値の組を取得する（挿入順） |
| `equals` | 等しいか判定する |
| `hash` | ハッシュ値を計算する（`OrderedMapValueHashFunction` を指定したとき） |
| `empty` | 空か判定する |
| `clear` | 全要素を削除する |
| `copy` | コピーする |

#### linkedhashmap（[linkedhashmap_template](./src/container/linkedhashmap/linkedhashmap_template.iec)）

Robin Hood の HashMap と双方向のリンクで、順序を保つ連想配列です。`LinkedHashMapAccessOrder true` を指定すると、アクセス順（LRU）のモードになります。

| POU | 説明 |
|---|---|
| `init` | 初期化する |
| `upsert` | 挿入または更新する |
| `lookup` | キーを探して値を取得する（アクセス順のモードでは順序を更新する） |
| `delete` | キーを削除する |
| `contains` | キーがあるか判定する |
| `len` | 要素数を返す |
| `keys` | 全キーを取得する（挿入順・アクセス順） |
| `values` | 全値を取得する（挿入順・アクセス順） |
| `items` | 全キー・値の組を取得する（挿入順・アクセス順） |
| `equals` | 等しいか判定する |
| `hash` | ハッシュ値を計算する（`LinkedHashMapValueHashFunction` を指定したとき） |
| `empty` | 空か判定する |
| `clear` | 全要素を削除する |
| `copy` | コピーする |

#### hashset（[hashset_template](./src/container/hashset/hashset_template.iec)）

HashMap による集合です。

| POU | 説明 |
|---|---|
| `init` | 初期化する |
| `add` | 要素を追加する |
| `add_all` | 複数の要素を追加する |
| `remove` | 要素を削除する |
| `remove_all` | 複数の要素を削除する |
| `contains` | 要素があるか判定する |
| `len` | 要素数を返す |
| `elements` | 全要素を取得する |
| `equals` | 等しいか判定する |
| `hash` | ハッシュ値を計算する |
| `empty` | 空か判定する |
| `clear` | 全要素を削除する |
| `copy` | コピーする |

生成例（dint の要素）:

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

#### orderedset（[orderedset_template](./src/container/orderedset/orderedset_template.iec)）

OrderedMap による、挿入順を保つ集合です。

| POU | 説明 |
|---|---|
| `init` | 初期化する |
| `add` | 要素を追加する |
| `add_all` | 複数の要素を追加する |
| `remove` | 要素を削除する |
| `remove_all` | 複数の要素を削除する |
| `contains` | 要素があるか判定する |
| `len` | 要素数を返す |
| `elements` | 全要素を取得する（挿入順） |
| `equals` | 等しいか判定する（挿入順を考える） |
| `hash` | ハッシュ値を計算する（挿入順を考える） |
| `empty` | 空か判定する |
| `clear` | 全要素を削除する |
| `copy` | コピーする |

#### linkedhashset（[linkedhashset_template](./src/container/linkedhashset/linkedhashset_template.iec)）

LinkedHashMap による、挿入順を保つ集合です。`LinkedHashSetAccessOrder true` を指定すると、アクセス順（LRU）のモードになります。

| POU | 説明 |
|---|---|
| `init` | 初期化する |
| `add` | 要素を追加する（アクセス順のモードでは、既存の要素を末尾へ移す） |
| `add_all` | 複数の要素を追加する |
| `remove` | 要素を削除する |
| `remove_all` | 複数の要素を削除する |
| `contains` | 要素があるか判定する |
| `len` | 要素数を返す |
| `elements` | 全要素を取得する（挿入順・アクセス順） |
| `equals` | 等しいか判定する（順序を考える） |
| `hash` | ハッシュ値を計算する（順序を考える） |
| `empty` | 空か判定する |
| `clear` | 全要素を削除する |
| `copy` | コピーする |

#### stack（[stack_template](./src/container/stack/stack_template.iec)）

固定長の配列による LIFO のスタックです。

| POU | 説明 |
|---|---|
| `init` | 初期化する |
| `push` | 要素をスタックの頂に追加する |
| `pop` | スタックの頂の要素を取り出して削除する |
| `peek` | スタックの頂の要素を参照する（削除しない） |
| `len` | 要素数を返す |
| `empty` | 空か判定する |
| `clear` | 全要素を削除する |
| `equals` | 等しいか判定する（底から頂の順） |
| `hash` | ハッシュ値を計算する（`StackElementHashFunction` を指定したとき） |
| `copy` | コピーする |

生成例（dint の要素）:

`Dint_equals` と `Dint_hash` は、利用者が用意する関数です。定義の例は、[hashset](#hashsethashset_template) の生成例にあります。どちらのマクロも省けます。`StackElementEqualsFunction` を省くと `=` で比べ、`StackElementHashFunction` を省くと `hash` を生成しません。

```
{#define StackName dint}
{#define StackCapacity 64}
{#define StackElementType dint}
{#define StackElementEqualsFunction Dint_equals}
{#define StackElementHashFunction Dint_hash}
{#include <container/stack/stack_template.iec>}
```

#### priorityqueue（[priorityqueue_template](./src/container/priorityqueue/priorityqueue_template.iec)）

固定長の配列による優先度つきキュー（2 分ヒープ）です。入れた順に関係なく、最も小さい要素から取り出します。`push`・`pop` の時間は要素数の対数に比例します。

| POU | 説明 |
|---|---|
| `init` | 初期化する |
| `push` | 要素を追加する（満杯のときは `false`。`eno` は変えない） |
| `pop` | 先頭の要素（最も小さい要素）を取り出して削除する（空のときは `false`） |
| `peek` | 先頭の要素を参照する（削除しない） |
| `len` | 要素数を返す |
| `empty`・`full` | 空か・満杯か判定する |
| `clear` | 全要素を削除する |
| `copy` | コピーする |

生成例（dint の要素。小さい値から取り出す）:

```
{#define PriorityQueueName dint}
{#define PriorityQueueCapacity 64}
{#define PriorityQueueElementType dint}
{#include <container/priorityqueue/priorityqueue_template.iec>}
```

- 取り出す順は、`PriorityQueueLessFunction`（2 つの要素を受け取り、1 つ目を先に取り出すなら真を返す関数）で変えられます。省くと `<` で比べます。大きい値から取り出すなら `a > b` を返す関数を、構造体なら優先度のメンバーを比べる関数を指定します。
- 順序が同じ要素どうしを取り出す順は決まっていません（ヒープは安定ではありません）。同じ優先度の中で入れた順に取り出すには、要素に通し番号を持たせ、比較の関数で通し番号も比べます（例: [test/container/priorityqueue/priorityqueue_types.iec](./test/container/priorityqueue/priorityqueue_types.iec) の `PqTestJob_before`）。

#### ringbuffer（[ringbuffer_template](./src/container/ringbuffer/ringbuffer_template.iec)）

FIFO のリングバッファです。`overwrite=true` で初期化すると、満杯のときに最も古いデータを上書きします（最新のログの記録に向きます）。

| POU | 説明 |
|---|---|
| `init` | 初期化する（容量と上書きのモードを指定する） |
| `enqueue` | 要素を追加する |
| `dequeue` | 要素を取り出す |
| `len` | 保持している要素の数を返す |
| `empty` / `full` | 空か・満杯かを返す |
| `clear` | すべての要素を消す（容量と上書きのモードは変えない） |
| `peek` | 最も古い要素を、取り出さずに読む |
| `get` | 古い方から数えた位置（0 が最も古く、`len` - 1 が最も新しい）の要素を、取り出さずに読む |

- `init` の容量（`buf_size`）は、1 以上、要素の配列の大きさ以下にします。容量が範囲外のとき、`init`・`enqueue`・`dequeue`・`peek`・`get` は `eno` を偽にします。
- `dequeue`・`peek` は空のとき、`get` は位置が範囲外のとき、`false` を返します（`eno` は変えません）。
- 初期化していない（`init` を呼んでいない）リングバッファに対して、`len`・`empty`・`full`・`clear` は `eno` を偽にします（そのときの戻り値は使いません）。

### [control](./src/control)

制御のライブラリです（[control.iec](./src/control/control.iec)）。周期は引数 `sample_time`（秒）で受け取り、引数の誤りは `eno := false` で知らせます（出力と状態は前回のまま）。入力 `reset` が真のとき、状態を初期値に戻します。

IEC 61131-10 XML生成コマンド: `jiecc ./src/control/control.iec -I./src -o ./src/control/control.xml -t omron`

| POU | 種類 | 説明 |
|---|---|---|
| `Control_pid` | ファンクションブロック | 並列形の PID（`kp * e + ki * ∫e + kd * 微分`）。出力の上下限、アンチワインドアップ（上下限に達したら、その向きの積分を止める）、手動・自動の切替（切り替えても出力が飛ばない）、微分先行（測定値の微分）、不完全微分（時定数 `derivative_filter`） |
| `Control_ramp` | ファンクションブロック | 目標値へ、毎秒 `rate` 以内の変化で近づける |
| `Control_onOff` | ファンクションブロック | 二位置（オンオフ）制御。目標値の上下に幅 `band_width` のヒステリシスを持つ。`cooling_mode` が偽なら加熱（測定値が下がるとオン）、真なら冷却（上がるとオン） |
| `Control_timeProportional` | ファンクションブロック | 時間比例出力（周期の長い PWM）。`cycle_time` 秒の周期のうち `duty_percent` % の間だけ出力をオンにする。`Control_pid` の出力（0〜100 %）で、ヒーターの SSR やオンオフ弁を動かすのに使う。`min_pulse` より短いオン・オフは出さない。時間は呼び出しの回数で数える（デューティは周期の先頭で読む）。`reset` が真の間は出力をオフにし、偽に戻った最初の呼び出しから新しい周期を始める |

- NJ/NX には、オートチューニング付きの 2 自由度 PID（`PIDAT`・`PIDAT_HeatCool`）と、多段のプログラムパターン（`AC_StepProgram`）があります。omron でしか使わない場合は、標準命令も検討してください。これらの POU は、簡素で、ベンダーをまたいで同じ書き方で使え、テストで振る舞いを確かめられます。
- 使い方は、[samples/pid_loop](./samples/pid_loop) を参照してください。

### [convert](./src/convert)

文字列と数値の変換のライブラリです（[convert.iec](./src/convert/convert.iec)）。どのターゲットでも同じ規則・同じエラー検出で変換します。不正な文字列や範囲外の値は `eno := false` で知らせます。

IEC 61131-10 XML生成コマンド: `jiecc ./src/convert/convert.iec -I./src -o ./src/convert/convert.xml -t omron`

| POU | 説明 |
|---|---|
| `Convert_stringToDint`・`Convert_stringToLint` | 10 進の整数の文字列を変換する。前後の空白・タブ、先頭の `+`、数字の間の `_`（IEC 61131-3 のリテラルと同じ規則。`1_000`）を許す |
| `Convert_stringToLreal` | 10 進の実数の文字列（`-1.5e-3`、`.5`、`5.` など）を変換する。`nan`・`inf` は受け付けない |
| `Convert_stringToBool` | `true`・`false`・`1`・`0`（大文字・小文字を区別しない） |
| `Convert_hexToDword`・`Convert_hexToLword` | 16 進の文字列（接頭辞 `0x`・`16#` は任意。`16#FF_FF` も可）を変換する |
| `Convert_scanDint`・`Convert_scanLint`・`Convert_scanLreal` | 文字列の途中（`pos`）から数を読み、`pos` を読み終えた次の位置に進める（電文の解析に使う） |
| `Convert_lrealToFixed` | 小数点以下の桁数を決めた固定小数点の文字列にする（ちょうど半分は 0 から遠い方へ丸める） |
| `Convert_lrealToGeneral` | C の `%g` に近い短い文字列にする（有効数字は 1〜15 桁で、既定 15 桁。`0.1`・`1.5e-7`・`1e+20`）。出力は JSON の数値の文法に合う |

- `Convert_stringToLreal` は、有効数字 15 桁以内で、最後の桁の 10 進の指数が -22〜22 なら正しく丸めます。それ以外は最後の桁が 1 ずれることがあります（相対誤差は 1e-15 程度）。
- `Convert_lrealToFixed` は、LREAL の 2 進の値そのものを丸めます（`1.005` は 1.00499999… なので、小数 2 桁で `1.00`）。`Convert_lrealToGeneral` は、10 のべき乗を掛けてから丸めるので、最後の桁が 2 進の値と 1 ずれることがあり、ちょうど半分は切り上げます（`0.25` の 1 桁は `0.3`）。

### [datetime](./src/datetime)

日付と時刻（DT）のライブラリです（[datetime.iec](./src/datetime/datetime.iec)）。年月日・時分秒との変換、日・月の加算、Unix 時刻、ISO 8601（RFC 3339）の文字列との変換、書式を指定した文字列への変換を行います。扱う範囲は 1970-01-01T00:00:00〜2399-12-31T23:59:59.999999999 で、範囲外の入力・結果は `eno := false` で知らせます。

IEC 61131-10 XML生成コマンド: `jiecc ./src/datetime/datetime.iec -I./src -o ./src/datetime/datetime.xml -t omron`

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
| `DateTime_format` | 書式を指定して文字列にする（strftime と同じ書き方）。`%Y`（年 4 桁）・`%y`（年の下 2 桁）・`%m`・`%d`・`%H`・`%M`・`%S`・`%f`（マイクロ秒 6 桁）・`%3f`（ミリ秒）・`%6f`・`%9f`（ナノ秒）・`%j`（年内の日 3 桁）・`%u`（曜日。月曜 1〜日曜 7）・`%%`。数は 0 で埋め、秒未満は切り捨てる。ほかの文字はそのまま写す。例: `%Y/%m/%d %H:%M:%S` は `2026/12/02 09:30:00`、`log_%y%m%d_%H%M%S.csv` は `log_261202_093000.csv` |

- 暦の計算は整数だけで行い、DT との変換だけをターゲットごとに分けています。OMRON は `DtToDateStruct`・`DateStructToDt`（`_sDT`）を使い、jier は TIME の加減算で計算します。
- 1970 年より前と 2400 年以後は扱いません（OMRON の DT の範囲は 1970-01-01〜2554-07-21）。うるう秒は扱いません。
- `DateTime_fromIso8601` は大文字の `T`・`Z` だけを受け付け、前後の空白はエラーにします。

### [encoding](./src/encoding)

エンコーディングのライブラリです。ファイルごとに取り込みます。

IEC 61131-10 XML生成コマンド: `jiecc ./src/encoding/<ファイル>.iec -I./src -o ./src/encoding/<ファイル>.xml -t omron`

| ファイル | POU | 説明 |
|---|---|---|
| [base64.iec](./src/encoding/base64.iec) | `base64encode`・`base64decode` | Base64 |
| [base64url.iec](./src/encoding/base64url.iec) | `base64url_encode`・`base64url_decode` | Base64URL（RFC 4648 §5。URL-safe、パディングなし）。JWT・OAuth2 などの Web API で使われる、`-`・`_` を使う Base64 の亜種 |
| [percent.iec](./src/encoding/percent.iec) | `percentencode`・`percentdecode` | パーセントエンコーディング（URL エンコード） |
| [hex.iec](./src/encoding/hex.iec) | `hexencode`・`hexdecode` | 16 進 |
| [json_string.iec](./src/encoding/json_string.iec) | `json_escape`・`json_unescape` | JSON の文字列のエスケープ・アンエスケープ（RFC 8259）。REST API へ送る JSON の文字列の値に使う |
| [bcd.iec](./src/encoding/bcd.iec) | `bcd_encode`・`bcd_decode` | Packed BCD。HMI・計量器・Modbus 機器など、産業機器との通信で使われる |

### [fft](./src/fft)

高速フーリエ変換（FFT）のライブラリです（[fft.iec](./src/fft/fft.iec)）。複素数の FFT と逆変換、実数の信号の FFT と逆変換、スペクトルの振幅・パワー・位相、窓関数があります。振動の周波数分析などに使います。畳み込み・相関・dB 変換・ピークの検出はありません（ピークの探し方は利用例を参照してください）。誤りは `eno := false` で知らせます（[仕様](#仕様)の「誤り」）。

IEC 61131-10 XML生成コマンド: `jiecc ./src/fft/fft.iec -I./src -o ./src/fft/fft.xml -t omron`

| POU | 説明 |
|---|---|
| `Fft_forward(re, im)` | 複素数の FFT（その場で変換。スケーリングなし） |
| `Fft_inverse(re, im)` | 複素数の逆 FFT（その場で変換。1/N 倍） |
| `Fft_rfft(samples, out_re, out_im)` | 実数の信号 N 点の FFT。片側の N/2 + 1 点を出す（NumPy の `rfft` と同じ値） |
| `Fft_irfft(in_re, in_im, samples)` | `Fft_rfft` の逆変換。片側の M 点から実数の信号 2(M - 1) 点を出す（NumPy の `irfft` と同じ値） |
| `Fft_amplitude(re, im, window_gain, amplitude)` | 片側スペクトルの振幅（物理的な振幅。窓の補正つき） |
| `Fft_power(re, im, window_gain, power)` | 片側スペクトルのパワー（合計が信号の二乗平均になる） |
| `Fft_phase(re, im, phase)` | 位相 `atan2(im, re)`（ラジアン） |
| `Fft_window_rectangular(window_values)` | 矩形窓（すべて 1.0） |
| `Fft_window_hann(window_values)` | Hann 窓 |
| `Fft_window_hamming(window_values)` | Hamming 窓 |
| `Fft_window_blackman(window_values)` | Blackman 窓 |
| `Fft_window_flattop(window_values)` | フラットトップ窓 |
| `Fft_window_gain(window_values)` | 窓の係数の平均（コヒーレントゲイン）を返す |

すべて関数です。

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

- 使い方は、[samples/fft_vibration](./samples/fft_vibration) を参照してください。

#### 仕様

- **定義と正規化**: NumPy（`numpy.fft`）と同じです。
  - 順変換: `X[k] = Σ_{n=0}^{N-1} x[n] · exp(-2πi·k·n/N)`（k = 0〜N-1）。スケーリングはしません（1 倍）。
  - 逆変換: `x[n] = (1/N) · Σ_{k=0}^{N-1} X[k] · exp(+2πi·k·n/N)`。1/N 倍するので、順変換の後に逆変換すると元に戻ります。
- **点の数**: FFT の点の数 N は 2 のべき乗（1, 2, 4, 8, …）に限ります。それ以外の N は `eno := false` です。アルゴリズムは、ビット反転の並べ替えと、基数 2 の Cooley-Tukey の繰り返し（再帰なし）です。複素数の FFT（`Fft_forward`・`Fft_inverse`）は N = 1 も受け付け、そのまま返します。実数の FFT（`Fft_rfft`・`Fft_irfft`）は N が 2 以上です。
- **複素数の持ち方**: 複素数の列は、実部の配列 `re` と虚部の配列 `im` の 2 つの `lreal` の配列で渡します（`var_in_out` の可変長配列。構造体の型はありません）。配列は正規配列（下限が 0、要素数 1 以上）にします。
- **配列の長さ**:
  - `Fft_forward`・`Fft_inverse`: `re` と `im` は同じ N 要素。結果で上書きします。
  - `Fft_rfft`: `samples` は N 要素（変えません）。`out_re`・`out_im` は N/2 + 1 要素。
  - `Fft_irfft`: `in_re`・`in_im` は同じ M 要素（M は 2 以上。変えません）。`samples` は N = 2(M - 1) 要素で、N は 2 のべき乗。
  - `Fft_amplitude`・`Fft_power`: `re`・`im`・出力は同じ M 要素（M は 2 以上）。N = 2(M - 1) として計算します。2 のべき乗でなくてもかまいません。
  - `Fft_phase`: `re`・`im`・`phase` は同じ要素数（1 以上）。
  - 窓関数: `window_values` は 1 以上の任意の長さ（2 のべき乗でなくてよい）。
- **実行の時間**: どの関数も、1 回の呼び出しで変換を終えます（複数の周期に分けるファンクションブロックではありません）。N 点の複素 FFT は、(N/2)·log2(N) 回のバタフライ（それぞれ複素数の掛け算 1 回）と、N - 1 回の `cos`・`sin` の計算です。N = 1024 なら 5120 回のバタフライです。実数の FFT は N/2 点の複素 FFT と、N/2 回程度の前後の処理です。大きな N を使うときは、タスクの周期に収まるかを確かめてください。
- **回転因子**: 回転因子 `exp(∓2πi·j/L)` は、使うたびに `cos` と `sin` で計算します。漸化式（誤差がたまる）や、利用者が渡す表は使いません。
- **実数の FFT**: `Fft_rfft` は、N 点の実数の信号を N/2 点の複素数 `z[n] = x[2n] + i·x[2n+1]` に詰め、N/2 点の複素 FFT をした後、偶数番目と奇数番目のスペクトルに分けて合成します（`X[k] = E[k] + exp(-2πi·k/N)·O[k]`）。出力は片側の N/2 + 1 点（k = 0〜N/2）で、残りの半分は `X[N-k] = conj(X[k])` です。`out_im[0]` と `out_im[N/2]` は 0 です。作業用の配列は要りません（`out_re`・`out_im` を使います）。`Fft_irfft` はその逆で、同じく N/2 点の複素 FFT を使います（作業用に `samples` を使います）。`in_im[0]`（直流）と `in_im[M-1]`（ナイキスト周波数）は無視します（NumPy と同じ）。
- **振幅**（`Fft_amplitude`）: 正弦波の振幅そのもの（物理的な振幅）を返します。k = 0（直流）と k = N/2（ナイキスト周波数）は `|X[k]| / N`、それ以外は `2·|X[k]| / N` で、さらに `window_gain` で割ります。振幅 A の正弦波の周波数がちょうどビン k（周波数 `k · fs / N`、fs はサンプリング周波数）にあれば、`amplitude[k] = A` です。一定のオフセットは `amplitude[0]` になります。
- **パワー**（`Fft_power`）: 片側のパワーです。k = 0 と k = N/2 は `|X[k]|² / N²`、それ以外は `2·|X[k]|² / N²` で、さらに `window_gain²` で割ります。`window_gain = 1` のとき、パワーの合計は信号の二乗平均 `mean(x[n]²)` に等しくなります（パーセバルの定理）。振幅 A の正弦波は `A² / 2` です。
- **位相**（`Fft_phase`）: `atan2(im[k], re[k])`（ラジアン、-π〜π）。`Math_atan2`（[atan2.iec](./src/math/atan2.iec)）を使います。`A·cos(2π·k·n/N + φ)` のビン k の位相は φ です。振幅が 0 に近いビンの位相には意味がありません。
- **窓の補正**: `window_gain` は窓の係数の平均（コヒーレントゲイン、`Fft_window_gain` の値）です。窓を掛けると振幅が係数の平均の倍率で小さくなるので、`Fft_amplitude`・`Fft_power` に渡して補正します。既定値は 1.0（窓なし）で、0 より大きくなければいけません。
- **窓関数**: 窓ごとに別の関数です。FFT 用の周期的な定義（長さ L、分母 L。SciPy の `get_window(..., fftbins=True)` と同じ）で、`w[n] = Σ_k (-1)^k · a_k · cos(2π·k·n/L)`（n = 0〜L-1）です。長さ 1 の窓は 1.0 です（SciPy と同じ）。窓を信号に掛けるには、`Vector_elementwise_mul`（[arithmetic.iec](./src/vector/arithmetic.iec)）を使います（専用の関数はありません）。

  | 窓 | 係数 | 係数の平均（L が十分大きいとき） |
  |---|---|---|
  | 矩形（`Fft_window_rectangular`） | すべて 1.0 | 1 |
  | Hann（`Fft_window_hann`） | a0 = 0.5, a1 = 0.5 | 0.5 |
  | Hamming（`Fft_window_hamming`） | a0 = 0.54, a1 = 0.46 | 0.54 |
  | Blackman（`Fft_window_blackman`） | a0 = 0.42, a1 = 0.5, a2 = 0.08 | 0.42 |
  | フラットトップ（`Fft_window_flattop`） | a0 = 0.21557895, a1 = 0.41663158, a2 = 0.277263158, a3 = 0.083578947, a4 = 0.006947368（SciPy の `flattop` と同じ） | 0.21557895 |

  フラットトップ窓は、ビンの間の振幅の誤差が小さいので、振幅を測るのに向きます。係数の一部はわずかに負になります。
- **誤り**: 次のときは `eno := false` を返し、出力と `var_in_out` の配列を変えません。
  - 配列が正規配列でない（下限が 0 でない、など）
  - FFT の N が 2 のべき乗でない（`Fft_rfft`・`Fft_irfft` は N が 2 未満も）
  - 長さが合わない（`re` と `im`、`Fft_rfft` の出力が N/2 + 1 要素でない、`Fft_irfft` の出力が 2(M - 1) 要素でない、スペクトルの関数の出力が入力と同じ要素数でない）
  - `Fft_amplitude`・`Fft_power` の M が 2 未満、または `window_gain` が 0 以下

### [hash](./src/hash)

ハッシュ・CRC・チェックサムのライブラリです。ファイルごとに取り込みます。CRC32・MD5・SHA は、文字列を受け取る版（`_string`）と、バイト配列を受け取る版（`_bytes`。`offset`・`length` を指定できる）があります。

IEC 61131-10 XML生成コマンド: `jiecc ./src/hash/<ファイル>.iec -I./src -o ./src/hash/<ファイル>.xml -t omron`

| ファイル | POU | 説明 |
|---|---|---|
| [crc32.iec](./src/hash/crc32.iec) | `CRC32_string`・`CRC32_bytes` | CRC32 |
| [crc16.iec](./src/hash/crc16.iec) | `CRC16_modbus`・`CRC16_ccittFalse`・`CRC16_xmodem`・`CRC16_arc`・`CRC16_kermit` | CRC-16/MODBUS・CRC-16/CCITT-FALSE・CRC-16/XMODEM・CRC-16/ARC（CRC-16/IBM）・CRC-16/KERMIT（CRC-16/CCITT）。バイト配列の CRC を `word` で返す（`offset`・`length` を指定できる。作業用の配列は要らない）。引数 `crc_init` に前の配列の結果を渡すと、2 つの配列にまたがる電文の CRC を続けて計算できる |
| | `CRC16_toHex` | CRC を 4 桁の 16 進の文字列（小文字）にする |
| [crc8.iec](./src/hash/crc8.iec) | `CRC8_smbus`・`CRC8_maxim`・`CRC8_j1850`・`CRC8_nrsc5` | CRC-8/SMBUS（SMBus・PMBus の PEC）・CRC-8/MAXIM-DOW（1-Wire）・CRC-8/SAE-J1850（車載）・CRC-8/NRSC-5（Sensirion の I2C センサー）。バイト配列の CRC を `byte` で返す。引数は `CRC16_*` と同じ（`offset`・`length`・`crc_init`） |
| [checksum.iec](./src/hash/checksum.iec) | `Checksum_sum8`・`Checksum_xor8`・`Checksum_lrc` | 8 ビットの和・全バイトの XOR・Modbus ASCII の LRC（16 進の文字を 2 進のバイトに戻した後のバイト列に使う） |
| [md5.iec](./src/hash/md5.iec) | `MD5_string`・`MD5_bytes` | MD5 |
| [sha1.iec](./src/hash/sha1.iec) | `SHA1_string`・`SHA1_bytes` | SHA-1 |
| [sha256.iec](./src/hash/sha256.iec) | `SHA256_string`・`SHA256_bytes` | SHA-256 |
| [hmac.iec](./src/hash/hmac.iec) | `HMAC_SHA256_string`・`HMAC_SHA256_bytes` | HMAC-SHA256（RFC 2104。鍵つきのメッセージ認証コード）。結果は 64 桁の 16 進の文字列（小文字）。作業用の配列は、メッセージの長さ（32 未満なら 32）+ 136 個以上（鍵が 64 バイトを超えるときは、鍵の長さ + 72 個以上も必要） |
| [sha512.iec](./src/hash/sha512.iec) | `SHA512_string`・`SHA512_bytes` | SHA-512 |

- Modbus RTU の電文には、CRC を下位バイト、上位バイトの順に付けます。例: 要求 `01 03 00 00 00 0A` の CRC は `16#CDC5` なので、電文は `01 03 00 00 00 0A C5 CD` です。

  ```
  crc := CRC16_modbus(dat:=frame, offset:=0, length:=6);
  frame[6] := word_to_byte(crc and word#16#00FF);              // C5
  frame[7] := dint_to_byte(word_to_dint(crc) / 256);           // CD
  ```

- 使い方は、[samples/modbus_crc](./samples/modbus_crc) を参照してください。

- HMAC-SHA256 は、鍵とメッセージを渡します。文字列の版は、鍵もメッセージも ASCII の文字列です。バイト配列の版は、鍵の長さを `key_length`、メッセージの範囲を `offset`・`length` で指定できます（メッセージと作業用の配列に、同じ配列は渡せません）。

  ```
  // work: array[0..199] of byte;
  mac := HMAC_SHA256_string(key_text:='key', txt:='The quick brown fox jumps over the lazy dog', work:=work);
  // f7bc83f430538424b13298e6aa6fb143ef4d59a14946175997479dbc2d1a3cd8
  ```

### [interp](./src/interp)

補間テーブルのライブラリです（[interp.iec](./src/interp/interp.iec)）。テーブルは `var_in_out` の可変長配列で渡すので、定数のテーブルは変数に入れてから渡します。

IEC 61131-10 XML生成コマンド: `jiecc ./src/interp/interp.iec -I./src -o ./src/interp/interp.xml -t omron`

| POU | 説明 |
|---|---|
| `Interp_linear1d(x_table, y_table, x_value, count := -1, extrapolate := false)` | 折れ線の線形補間。`x_table` は使う点の範囲で狭義の昇順。`count` で先頭から使う点の数を決める（末尾を使わないテーブルのため。-1 は全要素）。範囲外は、`extrapolate` が偽なら端の値、真なら端の区間を延長する。1 回の走査（点の数に比例する時間）で、昇順の確認と区間の探索を行う |
| `Interp_pchip1d(x_table, y_table, x_value, count := -1, extrapolate := false)` | 形を保つ滑らかな補間（PCHIP。区分的 3 次エルミート補間。MATLAB の `pchip`・SciPy の `PchipInterpolator` と同じ方法）。すべての点を通り、傾きが連続する。3 次スプラインと違い、行き過ぎない（点が増加する区間では増加し、極大・極小は表の点にだけできる）。センサーの校正曲線など、単調でなければならない特性に使う。引数は `Interp_linear1d` と同じ。範囲外は、`extrapolate` が偽なら端の値、真なら端の点の傾きの直線で延長する |
| `Interp_linear2d(x_axis, y_axis, table, x_value, y_value, x_count := -1, y_count := -1)` | 2 次元テーブルの双線形補間。`table[i, j]` が `(x_axis[i], y_axis[j])` の値。範囲外は端の値 |

使用例（ヒーターの温度から出力の上限を決める）:

```
var
	temps: array[0..3] of lreal := [0.0, 100.0, 200.0, 300.0];
	limits: array[0..3] of lreal := [100.0, 80.0, 50.0, 20.0];
	output_limit: lreal;
end
output_limit := Interp_linear1d(x_table:=temps, y_table:=limits, x_value:=current_temp);
```

- NJ/NX の `ScaleTrans` は 2 点の直線変換です。この関数は多点の折れ線で、ほかのベンダーでも同じ書き方で使えます。

### [json](./src/json)

JSON（RFC 8259）の組み立てと読み取りのライブラリです（[json.iec](./src/json/json.iec)）。MQTT・HTTP で送る JSON を作り、受け取った JSON から値を取り出します。JSON の文字列は、STRING（OMRON は 1,986 バイト）に収まる大きさに限ります。誤りは `eno := false` で知らせます。

IEC 61131-10 XML生成コマンド: `jiecc ./src/json/json.iec -I./src -o ./src/json/json.xml -t omron`

組み立て（`JsonWriter_t` を `var_in_out` で渡します）:

| POU | 説明 |
|---|---|
| `Json_writerInit` | 空にする |
| `Json_beginObject`・`Json_endObject`・`Json_beginArray`・`Json_endArray` | オブジェクト・配列を開く・閉じる |
| `Json_addString`・`Json_addDint`・`Json_addLint`・`Json_addLreal`・`Json_addBool`・`Json_addNull` | 値を書く。オブジェクトの中では `key` が要り、配列の中と最上位では `key` を空にする |
| `Json_writerText` | できた JSON の文字列を返す（失敗していた、または閉じていない入れ子があればエラー） |

読み取り（パス `a.b[2].c` で値を 1 つ探します。木は作りません）:

| POU | 説明 |
|---|---|
| `Json_exists` | パスの値があるか（無いときは FALSE を返し、エラーにしない） |
| `Json_getString`・`Json_getDint`・`Json_getLint`・`Json_getLreal`・`Json_getBool` | 値を取り出す。型が違えばエラー。整数の取り出しで小数点・指数があればエラー |
| `Json_isNull` | 値が null か |
| `Json_count` | 配列の要素数、オブジェクトのメンバー数 |
| `Json_getRaw` | 値の JSON の文字列そのもの（入れ子の一部を、別の呼び出しに渡す） |
| `Json_validate` | 文字列の全体が正しい JSON か |

- 組み立てで一度失敗すると（STRING に収まらない、キーが文脈に合わない、深さが `JSON_MAX_DEPTH`（既定 16）を超える、NaN・無限大を書こうとしたなど）、以後の呼び出しはすべて失敗し、文字列は変わりません。最後に `Json_writerText` の `eno` を確かめれば、途中の失敗も分かります。
- パスは `''`（全体）、`name`、`a.b`、`items[2]`、`items[2].id`、`[0]` の形です。キーに `.`・`[`・`]` を含むものは指定できません。同じキーが 2 つあれば、先のものを使います。
- 取り出しの関数は、値までの途中だけを読んで確かめます。全体を確かめるときは `Json_validate` を使います。
- 文字列の UTF-8 の文字は、そのまま書き、そのまま読みます（正しい UTF-8 かは確かめません）。`\uXXXX` は U+0001〜U+007F だけを読みます（途中のキーにそれ以外があっても、そのキーを飛ばして探します）。
- 空のキー（`""`）は、書けず、パスで指定できません。

### [linalg](./src/linalg)

行列を中心にした線形代数のライブラリです（[linalg.iec](./src/linalg/linalg.iec)）。

IEC 61131-10 XML生成コマンド: `jiecc ./src/linalg/linalg.iec -I./src -o ./src/linalg/linalg.xml -t omron`

| ファイル | POU | 説明 |
|---|---|---|
| [matrix/arithmetic.iec](./src/linalg/matrix/arithmetic.iec) | `Matrix_add`・`Matrix_sub`・`Matrix_scale` | 加減算・スカラー倍 |
| | `Matrix_multiply` | 行列の積 |
| | `Matrix_transpose` | 転置 |
| | `Matrix_vector_multiply` | 行列とベクトルの積 |
| [matrix/inverse.iec](./src/linalg/matrix/inverse.iec) | `Matrix_inverse` | 逆行列 |
| [matrix/properties.iec](./src/linalg/matrix/properties.iec) | `Matrix_determinant`・`Matrix_trace`・`Matrix_rank` | 行列式・トレース・ランク |
| | `Matrix_norm_frobenius`・`Matrix_norm_spectral`・`Matrix_norm_l1`・`Matrix_norm_linf` | 行列のノルム（`Matrix_norm_spectral` は、行数と列数の小さい方が 32 以下の行列） |
| [decomposition/lu.iec](./src/linalg/decomposition/lu.iec) | `Matrix_lu_decompose` | LU 分解 |
| [decomposition/qr.iec](./src/linalg/decomposition/qr.iec) | `Matrix_qr_decompose` | QR 分解 |
| [decomposition/cholesky.iec](./src/linalg/decomposition/cholesky.iec) | `Matrix_cholesky_decompose` | コレスキー分解 |
| [decomposition/svd.iec](./src/linalg/decomposition/svd.iec) | `Matrix_svd_decompose` | 特異値分解（SVD） |
| [eigenvalue/eigenvalue.iec](./src/linalg/eigenvalue/eigenvalue.iec) | `Matrix_eigenvalue_compute` | 固有値（対称行列。対称でない行列はエラー） |
| [eigenvalue/eigenvector.iec](./src/linalg/eigenvalue/eigenvector.iec) | `Matrix_eigenvector_compute` | 固有ベクトル |
| [solve/gaussian.iec](./src/linalg/solve/gaussian.iec) | `Matrix_solve_gaussian` | 連立方程式（ガウスの消去法） |
| [solve/iterative.iec](./src/linalg/solve/iterative.iec) | `Matrix_solve_iterative` | 連立方程式（反復法） |
| [solve/least_squares.iec](./src/linalg/solve/least_squares.iec) | `Matrix_solve_least_squares` | 最小二乗法 |
| [transform/rotation.iec](./src/linalg/transform/rotation.iec) | `Matrix_rotation_2d`・`Matrix_rotation_z` | 座標変換の回転 |
| [transform/scaling.iec](./src/linalg/transform/scaling.iec) | `Matrix_scaling_2d`・`Matrix_scaling_3d` | 座標変換の拡大縮小 |
| [transform/translation.iec](./src/linalg/transform/translation.iec) | `Matrix_translation_2d`・`Matrix_translation_3d` | 座標変換の並進 |

### [math](./src/math)

数学関数のライブラリです。ファイルごとに取り込みます。

IEC 61131-10 XML生成コマンド: `jiecc ./src/math/<ファイル>.iec -I./src -o ./src/math/<ファイル>.xml -t omron`

| ファイル | POU | 説明 |
|---|---|---|
| [floor.iec](./src/math/floor.iec) | `Math_floor` | 床関数（floor） |
| [ceil.iec](./src/math/ceil.iec) | `Math_ceil` | 天井関数（ceil） |
| [trunc.iec](./src/math/trunc.iec) | `Math_trunc` | 0 の方向への切り捨て |
| [round.iec](./src/math/round.iec) | `Math_round` | 四捨五入（0.5 は 0 から遠い方へ） |
| [round_half_even.iec](./src/math/round_half_even.iec) | `Math_roundHalfEven` | 偶数丸め（0.5 ちょうどは偶数の方へ） |
| [round_to.iec](./src/math/round_to.iec) | `Math_roundTo` | 小数点以下 digits 桁への四捨五入（digits は -15〜15） |
| [atan2.iec](./src/math/atan2.iec) | `Math_atan2` | 2 引数のアークタンジェント |
| [clamp.iec](./src/math/clamp.iec) | `Math_clamp` | 値を下限と上限の範囲に収める |
| [lerp.iec](./src/math/lerp.iec) | `Math_lerp` | 線形補間 |
| [inverse_lerp.iec](./src/math/inverse_lerp.iec) | `Math_inverseLerp` | 線形補間の逆。値が 2 つの値の間のどこにあるかを比で返す（`(value - start_value) / (end_value - start_value)`。0〜1 に制限しない） |
| [wrap.iec](./src/math/wrap.iec) | `Math_wrap` | 値を `low_limit` 以上 `high_limit` 未満の範囲に、周期的に折り返す（角度・回転軸の位置・位相。`Math_wrap(370.0, 0.0, 360.0)` は 10.0、`Math_wrap(190.0, -180.0, 180.0)` は -170.0） |
| [deadband.iec](./src/math/deadband.iec) | `Math_deadband` | 不感帯。絶対値が `half_width` 以下なら 0、外側は `half_width` だけ 0 に寄せる（帯の端で段差ができない） |
| [deg_to_rad.iec](./src/math/deg_to_rad.iec) | `Math_degToRad` | 度をラジアンにする |
| [rad_to_deg.iec](./src/math/rad_to_deg.iec) | `Math_radToDeg` | ラジアンを度にする |
| [sign.iec](./src/math/sign.iec) | `Math_sign` | 符号（-1.0・0.0・1.0） |
| [hypot.iec](./src/math/hypot.iec) | `Math_hypot` | `sqrt(x^2 + y^2)`（桁あふれしない） |
| [fmod.iec](./src/math/fmod.iec) | `Math_fmod` | 浮動小数点の剰余（C の `fmod` と同じ値） |
| [gcd.iec](./src/math/gcd.iec) | `Math_gcd` | 最大公約数（lint） |
| [lcm.iec](./src/math/lcm.iec) | `Math_lcm` | 最小公倍数（lint） |
| [is_close.iec](./src/math/is_close.iec) | `Math_isClose` | 2 つの値が近いか（Python の `math.isclose` と同じ判定） |

- NaN と無限大を渡したときの結果は未定義です（環境によって、NaN や無限大を同じ方法で作れないため）。
- `Math_roundTo` は 2 進数で計算するので、2 進数で正確に表せない値は、見た目の 10 進数どおりには丸まりません（例: `Math_roundTo(1.015, 2)` は `1.015` が実際には `1.01499999999999990...` なので `1.01`）。
- NJ/NX シリーズには、役割が重なる標準命令があります。`Round`・`TRUNC`・`RoundUp`（整数を返す。これらの関数は `lreal` を返し、整数の範囲を超える値でも使える）、`FMod` です。omron でしか使わない場合は、標準命令も検討してください。これらの関数は、ベンダーをまたいで同じ書き方で使えます。

### [random](./src/random)

乱数の生成のライブラリです。FA の用途に要るアルゴリズムと統計分布を扱います。生成器ごとに、ファイルを取り込みます。

IEC 61131-10 XML生成コマンド: `jiecc ./src/random/<ファイル>.iec -I./src -o ./src/random/<ファイル>.xml -t omron`

| ファイル | 生成器（POU の接頭辞） | 説明 |
|---|---|---|
| [mersenne_twister.iec](./src/random/mersenne_twister.iec) | `MersenneTwister_`（状態 `MersenneTwister_t`） | 高速で、周期がとても長い（2^19937-1）疑似乱数の生成。[Python の random モジュール](https://docs.python.org/ja/3.12/library/random.html)でも使われている |
| [xorshift32.iec](./src/random/xorshift32.iec) | `Xorshift32_`（状態 `Xorshift32_t`） | 軽くて高速な疑似乱数の生成 |
| [lcg.iec](./src/random/lcg.iec) | `LCG_`（状態 `LCG_t`） | 線形合同法。資源の限られた組込みの PLC に向く、とても軽い決定論的な乱数の生成。式は `state := 1664525 * state + 1013904223`（Numerical Recipes の標準のパラメータ）。出力の下位のビットは周期が短い（最下位のビットは 0 と 1 を交互に繰り返す）。`nextIntInRange` は余りを使うので、幅（`max_val - min_val + 1`）が 2 なら 2 つの値が交互に、4 なら周期 4 で出る。幅が偶数のときは Mersenne Twister か Xorshift32 を、2 択には `nextBool`（最上位のビット）を使う |
| [lfsr32.iec](./src/random/lfsr32.iec) | `LFSR32_`（状態 `LFSR32_t`） | 32 ビットの Galois 線形帰還シフトレジスタ。PRBS のテストパターンの生成・基板の試験（ICT・ATE）・シリアル通信のスクランブル・BIST に向く。多項式 `0xB4BCD35C`（既定）で、周期 2^32 − 1 の最大長系列を生成する |

各生成器の POU（表の名前の前に、生成器の接頭辞が付きます。例: `MersenneTwister_nextGaussian`。生成器の状態は、どの POU も `var_in_out` の引数 `self` に渡します。○: あり、-: なし、※: keyence を除く）:

| POU | 戻り値 | MersenneTwister | Xorshift32 | LCG | LFSR32 |
|---|---|:---:|:---:|:---:|:---:|
| `init(seed)` | - | ○ | ○ | ○ | ○ |
| `initByArray(seeds)` | - | ○ | - | - | - |
| `next()` | dword | ○ | ○ | - | - |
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

統計分布の POU（Mersenne Twister・Xorshift32）:

| POU | 用途 | 実装 |
|---|---|---|
| `nextGaussian(mean, sigma)` | SPC・工程の変動の模擬 | Box-Muller 変換 |
| `nextExponential(lambda)` | 故障の間隔（MTBF）の模擬 | 逆 CDF: `-LN(U)/lambda` |
| `nextPoisson(lambda)` | 不良の数・イベントの到着のモデル | Knuth のアルゴリズム（`0 < lambda <= 500`。1 回に約 `lambda + 1` 個の乱数を使う） |

- 使い方は、[samples/random_process_variation](./samples/random_process_variation) を参照してください。

### [signal](./src/signal)

信号処理（フィルタ・比較）のライブラリです（[signal.iec](./src/signal/signal.iec)）。状態を持つものはファンクションブロックで、周期に依存するものは周期（秒）を引数 `sample_time` で受け取ります。引数の誤りは `eno := false` で知らせ、ファンクションブロックは前回の出力と状態を保ちます。入力 `reset` が真のとき、状態を初期値に戻します。

IEC 61131-10 XML生成コマンド: `jiecc ./src/signal/signal.iec -I./src -o ./src/signal/signal.xml -t omron`

| POU | 種類 | 説明 |
|---|---|---|
| `Signal_deadband` | 関数 | 不感帯（範囲内は 0、範囲外は近い方の境界からの差）。NJ/NX の `Band` と同じ出力 |
| `Signal_lowPass` | ファンクションブロック | 一次遅れ（`alpha = sample_time / (time_constant + sample_time)`） |
| `Signal_rateLimiter` | ファンクションブロック | 変化率の上限（上昇・下降を別に指定） |
| `Signal_hysteresis` | ファンクションブロック | オン・オフの閾値を別に持つ比較 |
| `Signal_scale` | 関数 | 線形のスケーリング（入力の範囲 `in_low`〜`in_high` を出力の範囲 `out_low`〜`out_high` に写す。例: 4〜20 mA を 0〜100 % に）。`clamp := true` で出力の範囲に制限する。範囲は降順でもよい |
| `Signal_debounce` | ファンクションブロック | チャタリングの除去（入力が `on_delay` 秒オンを続けたらオン、`off_delay` 秒オフを続けたらオフにする。時間は呼び出しの回数で数える） |
| `Signal_movingAverage_<名前>` | テンプレート（[moving_average_template.iec](./src/signal/moving_average_template.iec)） | 単純移動平均。容量はマクロ `SignalMovingAverageCapacity` |
| `Signal_median_<名前>` | テンプレート（[median_template.iec](./src/signal/median_template.iec)） | メディアンフィルタ。容量はマクロ `SignalMedianCapacity`（奇数） |

- テンプレートは `signal.iec` の XML に入りません。使い方は、[samples/moving_average](./samples/moving_average) を参照してください。

### [stats](./src/stats)

統計のライブラリです（[stats.iec](./src/stats/stats.iec)）。

IEC 61131-10 XML生成コマンド: `jiecc ./src/stats/stats.iec -I./src -o ./src/stats/stats.xml -t omron`

| ファイル | POU | 説明 |
|---|---|---|
| [stats.iec](./src/stats/stats.iec) | `sampleSize` | サンプルサイズ |
| | `sum`・`mean`・`median` | 合計・平均・中央値 |
| | `variance`・`sampleVariance`・`standardDeviation`・`standardError` | 分散・標本分散・標準偏差・標準誤差 |
| | `skewness`・`kurtosis` | 歪度・尖度 |
| | `geometricMean`・`harmonicMean`・`coefficientOfVariation` | 幾何平均・調和平均・変動係数 |
| [descriptive/arithmetic_mean.iec](./src/stats/descriptive/arithmetic_mean.iec) | `Stats_arithmetic_mean`・`Stats_weighted_arithmetic_mean`・`Stats_moving_average` | 算術平均・重み付き算術平均・移動平均 |
| [descriptive/mean.iec](./src/stats/descriptive/mean.iec) | `Stats_mean`・`Stats_weighted_mean`・`Stats_trimmed_mean`・`Stats_winsorized_mean`・`Stats_mean_axis`・`Stats_mean_kahan` | 平均・重み付き平均・トリム平均・ウィンザー平均・2 次元配列の軸ごとの平均・Kahan の補償つきの平均 |
| [descriptive/geometric_mean.iec](./src/stats/descriptive/geometric_mean.iec)・[harmonic_mean.iec](./src/stats/descriptive/harmonic_mean.iec) | `Stats_geometric_mean`・`Stats_harmonic_mean` | 幾何平均・調和平均 |
| [descriptive/median.iec](./src/stats/descriptive/median.iec)・[mode.iec](./src/stats/descriptive/mode.iec) | `Stats_median`・`Stats_mode` | 中央値・最頻値 |
| [descriptive/variance.iec](./src/stats/descriptive/variance.iec) | `Stats_variance`・`Stats_sample_variance`・`Stats_variance_ddof`・`Stats_weighted_variance`・`Stats_variance_welford` | 分散・標本分散・自由度を指定した分散・重み付き分散・Welford 法の分散 |
| [descriptive/stddev.iec](./src/stats/descriptive/stddev.iec) | `Stats_stddev`・`Stats_population_stddev`・`Stats_sample_stddev` | 標準偏差（自由度を指定）・母標準偏差・標本標準偏差 |
| [descriptive/cv.iec](./src/stats/descriptive/cv.iec) | `Stats_coefficient_of_variation`・`Stats_relative_stddev` | 変動係数・相対標準偏差（百分率） |
| [descriptive/mad.iec](./src/stats/descriptive/mad.iec) | `Stats_mean_absolute_deviation`・`Stats_median_absolute_deviation` | 平均絶対偏差・中央絶対偏差 |
| [descriptive/standard_error.iec](./src/stats/descriptive/standard_error.iec) | `Stats_standard_error_mean`・`Stats_standard_error_proportion`・`Stats_standard_error_difference_of_means`・`Stats_standard_error_difference`・`Stats_standard_error_regression` | 標準誤差（平均・比率・2 つの平均の差・2 つのサンプルの差・線形回帰） |
| [descriptive/skewness.iec](./src/stats/descriptive/skewness.iec)・[kurtosis.iec](./src/stats/descriptive/kurtosis.iec) | `Stats_skewness`・`Stats_kurtosis` | 歪度・尖度 |
| [descriptive/correlation.iec](./src/stats/descriptive/correlation.iec) | `Stats_pearson`・`Stats_spearman` | Pearson・Spearman の相関係数 |
| [descriptive/covariance.iec](./src/stats/descriptive/covariance.iec) | `Stats_covariance`・`Stats_covariance_matrix` | 共分散・共分散行列 |
| [descriptive/quantiles.iec](./src/stats/descriptive/quantiles.iec) | `Stats_percentile`・`Stats_quartiles_desc`・`Stats_iqr` | パーセンタイル・四分位点・四分位範囲 |
| [descriptive/sums.iec](./src/stats/descriptive/sums.iec) | `Stats_sums_sum`・`Stats_sums_fsum`・`Stats_sums_sum_of_squares`・`Stats_sums_sum_of_products`・`Stats_sums_cumsum` | 総和・Kahan の補償つきの総和・平方和・積和・累積和 |
| [distributions/continuous/](./src/stats/distributions/continuous) | `Stats_<分布>_pdf`・`_cdf`・`_ppf`・`_mean`・`_variance`（`<分布>` は `normal`・`student_t`・`chi_square`・`exponential`・`uniform`） | 連続分布の確率密度・累積分布・分位点・平均・分散 |
| [distributions/discrete/](./src/stats/distributions/discrete) | `Stats_binomial_pmf`・`_cdf`・`_mean`・`_variance`、`Stats_binomial_coefficient`、`Stats_poisson_pmf`・`_cdf`・`_mean`・`_variance` | 離散分布（二項分布・ポアソン分布）の確率・累積分布・平均・分散と、二項係数 |
| [distributions/core/special_functions.iec](./src/stats/distributions/core/special_functions.iec) | `Stats_erf`・`Stats_erfc`・`Stats_gamma`・`Stats_lgamma`・`Stats_gammainc`・`Stats_gammaincc`・`Stats_beta`・`Stats_beta_incomplete`・`Stats_beta_continued_fraction` | 特殊関数（誤差関数・ガンマ関数・不完全ガンマ関数・ベータ関数・不完全ベータ関数とその連分数） |
| [inference/tests/t_tests.iec](./src/stats/inference/tests/t_tests.iec) | `Stats_t_test_1samp`・`Stats_t_test_ind`・`Stats_t_test_paired` | t 検定（1 標本・独立な 2 標本・対応のある 2 標本） |
| [inference/tests/chi_square_tests.iec](./src/stats/inference/tests/chi_square_tests.iec) | `Stats_chi_square_gof`・`Stats_chi_square_independence` | カイ二乗検定（適合度・独立性） |
| [inference/tests/normality_tests.iec](./src/stats/inference/tests/normality_tests.iec) | `Stats_jarque_bera`・`Stats_shapiro_wilk` | 正規性の検定 |
| [inference/tests/nonparametric_tests.iec](./src/stats/inference/tests/nonparametric_tests.iec) | `Stats_mann_whitney_u`・`Stats_wilcoxon_signed_rank` | ノンパラメトリック検定 |
| [inference/tests/test_core.iec](./src/stats/inference/tests/test_core.iec) | `Stats_TestResult`（型）、`Stats_p_value_normal_two_tailed`・`Stats_p_value_t_two_tailed`・`Stats_p_value_chi_square_right` | 検定の結果の型と p 値 |
| [inference/estimation/confidence_intervals.iec](./src/stats/inference/estimation/confidence_intervals.iec) | `Stats_ci_mean_t`・`Stats_ci_mean_unknown_var`・`Stats_ci_mean_known_var`・`Stats_ci_variance_chi_square`・`Stats_ci_variance`・`Stats_ci_proportion` | 信頼区間（平均・分散・比率。`Stats_ci_mean_unknown_var` は `Stats_ci_mean_t` の、`Stats_ci_variance` は `Stats_ci_variance_chi_square` の別名） |
| [inference/effect_size/effect_size.iec](./src/stats/inference/effect_size/effect_size.iec) | `Stats_cohens_d`・`Stats_hedges_g` | 効果量 |
| [quality/process_capability.iec](./src/stats/quality/process_capability.iec) | `Stats_cp`・`Stats_cpk` | 工程能力指数（規格の下限 `lsl` と上限 `usl` に対する Cp・Cpk。標準偏差は、使う値すべての標本標準偏差。この計算を Pp・Ppk と呼ぶ文献もある） |
| [quality/control_chart.iec](./src/stats/quality/control_chart.iec) | `Stats_xbar_r_limits`・`Stats_imr_limits`・`Stats_ewma` | 管理図の管理限界。`Stats_xbar_r_limits` は X-bar 管理図と R 管理図（群の大きさ 2〜10。データは群の順に 1 つの配列へ並べる。係数 A2・D3・D4 を使う）、`Stats_imr_limits` は個々の値と移動範囲の管理図（I-MR。係数 2.66 と 3.267）の中心線と上下の限界を出力で返す。`Stats_ewma` は指数加重移動平均（EWMA）の最後の値 |
| [descriptive/histogram.iec](./src/stats/descriptive/histogram.iec) | `Stats_histogram` | ヒストグラム。`low_limit`〜`high_limit` を等しい幅の区間に分け、区間ごとの個数を `bin_counts` に書く（区間の数は `bin_counts` の要素数。最後の区間だけ上端を含む）。範囲の外の個数は出力 `below_count`・`above_count`、戻り値は区間に入った個数 |
| [regression/linear_regression.iec](./src/stats/regression/linear_regression.iec) | `Stats_linear_regression`、`Stats_LinearRegressionResult`（型） | 単回帰 |
| [regression/correlation_tests.iec](./src/stats/regression/correlation_tests.iec) | `Stats_test_pearson_correlation` | Pearson の相関係数の検定 |
| [moments/raw_moments.iec](./src/stats/moments/raw_moments.iec)・[central_moments.iec](./src/stats/moments/central_moments.iec)・[standardized_moments.iec](./src/stats/moments/standardized_moments.iec) | `Stats_moment`・`Stats_central_moment`・`Stats_standardized_moment`・`Stats_skewness_from_moments`・`Stats_kurtosis_from_moments` | 原点まわり・中心・標準化のモーメントと、モーメントからの歪度・尖度 |
| [sequences/sort_select.iec](./src/stats/sequences/sort_select.iec) | `Stats_sorted_copy`・`Stats_select_kth` | 並べたコピー・k 番目に小さい値 |
| [sequences/rank.iec](./src/stats/sequences/rank.iec) | `Stats_rankdata` | 順位 |
| [sequences/quantile.iec](./src/stats/sequences/quantile.iec) | `Stats_quantile`・`Stats_quantiles` | 分位点・四分位点 |
| [sequences/accumulate.iec](./src/stats/sequences/accumulate.iec) | `Stats_sum`・`Stats_sum_kahan`・`Stats_sum_and_count`、`Stats_sum_acc`・`Stats_kahan_sum`・`Stats_mean_acc`・`Stats_welford_update`・`Stats_welford_finalize` | 合計と、1 つずつ値を足していく逐次の和・平均・分散 |

### [string_lib](./src/string_lib)

基本的な文字列操作のライブラリです（[string_lib.iec](./src/string_lib/string_lib.iec)）。JavaScript や Python に似た API です。

IEC 61131-10 XML生成コマンド: `jiecc ./src/string_lib/string_lib.iec -I./src -o ./src/string_lib/string_lib.xml -t omron`

| ファイル | POU | 説明 |
|---|---|---|
| [string_lib.iec](./src/string_lib/string_lib.iec) | `String_length` | 文字列の長さを返す |
| | `String_at`・`String_charAt` | 指定した位置の文字を返す |
| | `String_empty` | 空文字列か判定する |
| | `String_fromAsciiCharCode1` | ASCII コードから文字を作る |
| | `String_lower`・`String_upper` | 小文字・大文字にする |
| | `String_startswith`・`String_endswith` | 前方一致・後方一致を判定する |
| | `String_indexOf`・`String_lastIndexOf` | 位置を探す |
| | `String_includes` | 部分文字列を含むか判定する |
| | `String_remove` | 一部を削除する |
| | `String_reverse` | 逆順にする |
| | `String_substring` | 部分文字列を取り出す |
| | `String_trim`・`String_ltrim`・`String_rtrim` | 空白を取り除く |
| | `String_repeat` | 文字列を繰り返す |
| | `String_padStart`・`String_padEnd` | 桁を埋める |
| | `String_split` | 区切り文字で分ける |
| | `String_join` | 文字列の配列をつなぐ |
| | `String_substitute` | 文字列を置き換える |
| [equivalence.iec](./src/string_lib/equivalence.iec) | `String_asciiCharCodeAt` | 指定した位置の ASCII コードを返す |
| | `String_equals`・`String_hash` | 等しいか比べる・ハッシュ値を作る（`String_hash` は ASCII 以外の文字を含むと `eno = false` で 0 を返す。ハッシュマップなどのキーに使うと、そのキーはすべて同じ位置に集まり、結果は正しいが探索が線形になる） |
| [equivalence_caseinsensitive.iec](./src/string_lib/equivalence_caseinsensitive.iec) | `String_equalsAsciiIgnoreCase`・`String_hashAsciiIgnoreCase` | ASCII の大文字・小文字を区別せずに比べる・ハッシュ値を作る |

- IEC 61131-3 では文字のインデックスが 1 始まりですが、このライブラリは 0 始まりに統一しています。例: `String_indexOf('abcde', 'cd')` → `2`。ASCII の範囲外の文字の操作には制限があります。
- `equivalence.iec`・`equivalence_caseinsensitive.iec` は、`string_lib.iec` が include します。コンテナのキーの比較・ハッシュの関数として、単独で include することもできます（[samples/hashmap_string_to_dint](./samples/hashmap_string_to_dint)）。

### [vector](./src/vector)

ベクトル演算のライブラリです（[vector.iec](./src/vector/vector.iec)）。

IEC 61131-10 XML生成コマンド: `jiecc ./src/vector/vector.iec -I./src -o ./src/vector/vector.xml -t omron`

| ファイル | POU | 説明 |
|---|---|---|
| [constructors.iec](./src/vector/constructors.iec) | `Vector_zeros`・`Vector_ones`・`Vector_from_iterable` | ベクトルを作る |
| [arithmetic.iec](./src/vector/arithmetic.iec) | `Vector_add`・`Vector_sub`・`Vector_scale` | 加減算・スカラー倍 |
| | `Vector_dot` | 内積 |
| | `Vector_negate`・`Vector_elementwise_mul`・`Vector_elementwise_div` | 符号の反転・要素ごとの積・要素ごとの商 |
| | `Vector_linear_combination`・`Vector_equal` | 線形結合・比較 |
| [dot.iec](./src/vector/dot.iec) | `Vector_cross_product`・`Vector_cross_product_magnitude`・`Vector_cross_product_unit` | 外積・外積の大きさ・外積の単位ベクトル |
| | `Vector_scalar_triple_product`・`Vector_vector_triple_product` | スカラー三重積・ベクトル三重積 |
| | `Vector_angle_from_cross_product`・`Vector_is_parallel`・`Vector_is_orthogonal` | 角度・平行か・直交か |
| [norms.iec](./src/vector/norms.iec) | `Vector_norm_l1`・`Vector_norm_l2`・`Vector_norm_linf`・`Vector_norm_lp` | ノルム |
| | `Vector_normalize_l2` | 正規化 |
| | `Vector_distance_l1`・`Vector_distance_l2`・`Vector_distance_linf` | 距離 |
| | `Vector_is_unit` | 単位ベクトルか |
| [utils.iec](./src/vector/utils.iec) | `Vector_utils_is_regular`・`Vector_utils_is_zero` | 正規配列か・零ベクトルか |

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

## JiecLib 開発者向け

JiecLib のテスト（`test/`）は [JiecUnit](https://github.com/yunos0987/jiecunit) に依存しています（ライブラリ `src/` は依存しません）。外部依存の管理に Git submodule を使います。コーディング規約、検査の詳細、貢献の流れは [CONTRIBUTING.md](./CONTRIBUTING.md) を参照してください。

### サブモジュールを含むリポジトリのクローン

```
$ git clone https://github.com/yunos0987/jieclib.git
$ cd jieclib
$ git submodule update --init --recursive
```

JiecLib は、JiecUnit を確認した版のコミットに固定しています。`git pull` で固定の位置が変わったときは、次のコマンドでサブモジュールをその位置に合わせます。

```
$ cd jieclib
$ git submodule update --init --recursive
```

固定する JiecUnit の版を新しくするときは、`git submodule update --remote` で JiecUnit の最新に進め、すべての検査が通ることを確かめてから、`vendor/jiecunit` の変更をコミットします（README・CONTRIBUTING.md・AGENTS.md に書いた JiecUnit の版も直します）。

### JiecLib のテスト方法

単体テストに [JiecUnit](https://github.com/yunos0987/jiecunit) を使います。テストのコードは [test](./test) ディレクトリにあります。

すべてのライブラリとテストのコンパイルと、jier（`jiecc --run`）によるテストの実行は、次のコマンドで一度に行えます。Python 3 が必要です。最後に `All checks passed.` と表示されれば成功です。

```
$ cd jieclib
$ python scripts/run_tests.py
```

jiecc は、`--jiecc PATH`、環境変数 `JIECC`、`PATH` 上の `jiecc` の順に探します。コーディング規約の検査は `python scripts/lint.py` で行えます（jiecc は要りません）。名前と型の規則は、`python scripts/run_tests.py --compile-only --output-dir out` でコンパイルした後に、`python scripts/lint.py --xml-dir out` で検査します。オプションの詳細は [CONTRIBUTING.md](./CONTRIBUTING.md#テストの実行) を参照してください。

PLC メーカーのツールでテストを実行する場合は、次の手順に従います。

1. 次のコマンドを実行します。事前に [jiecc.exe](https://www.graviness.com/iec_61131-3/jiecc.html#Header.Jiecc%E3%81%AE%E3%83%80%E3%82%A6%E3%83%B3%E3%83%AD%E3%83%BC%E3%83%89%E3%81%A8%E5%AE%9F%E8%A1%8C%E6%96%B9%E6%B3%95) を jieclib ディレクトリの直下に置くか、jiecc があるディレクトリにパスを通しておいてください。

   ```
   $ cd jieclib
   $ jiecc ./test/string_lib/test_string_lib.iec -I./src -I./vendor/jiecunit -D_TEST_ -o ./test/string_lib/test_string_lib.xml -t omron
   ```

   `./test/string_lib/test_string_lib.xml` が生成されます。

2. [オムロン社製 Sysmac Studio の場合の単体テストサンプルの実行方法](https://github.com/yunos0987/jiecunit#%E3%82%AA%E3%83%A0%E3%83%AD%E3%83%B3%E7%A4%BE%E8%A3%BDsysmac-studio%E3%81%AE%E5%A0%B4%E5%90%88%E3%81%AE%E5%8D%98%E4%BD%93%E3%83%86%E3%82%B9%E3%83%88%E3%82%B5%E3%83%B3%E3%83%97%E3%83%AB%E3%81%AE%E5%AE%9F%E8%A1%8C%E6%96%B9%E6%B3%95)の手順 2 以降を実行します。

## ライセンス

このプロジェクトは MIT License の下でライセンスされています。詳細は [LICENSE](./LICENSE) ファイルを参照してください。
