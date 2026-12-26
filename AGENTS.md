# JiecLib Rules for AI Agents

JiecLib は、IEC 61131-3 ST 言語のライブラリです。コーディング規約・バージョン管理の詳細は [CONTRIBUTING.md](CONTRIBUTING.md) を参照してください。ここには重複して書きません。

## ファイルの形式

- 文字コードは UTF-8 BOM なし、改行コードは LF とする。
- バッチ処理で文字列を置換するときは、置換元のファイルの文字コードに注意する。
- IEC 61131-3 のキーワードはすべて小文字とする（例: `if` / `var` / `and`）。
- コーディング規約（命名規則・インデント・テストの書き方など）は [CONTRIBUTING.md](CONTRIBUTING.md#コーディング規約) に従う。

## バージョン

- `VERSION` は、リリース時に `release vX.Y.Z` という独立したコミットで更新する。機能追加・修正のコミットでは更新しない。手順は [CONTRIBUTING.md](CONTRIBUTING.md#バージョン管理) を参照する。

## テスト

- 変更後は、リポジトリルートで `python scripts/run_tests.py` を実行し、`All checks passed.` と表示されることを確認する。`src/` のライブラリと `test/` のテストを、各ファイルの先頭コメントに書かれたターゲットでコンパイルし、jier（`jiecc --run`）でテストを実行する。
- 変更したファイルだけを確認する場合は、ファイルやディレクトリを指定する（例: `python scripts/run_tests.py src/math test/math`）。コンパイルだけなら `--compile-only`、テストの実行だけなら `--run-only` を付ける。
- jiecc は、`--jiecc PATH`、環境変数 `JIECC`、`PATH` 上の `jiecc` の順に探す。
- `scripts/run_tests.py` は、`jiecc --help` に `--allow-narrowing` があれば（Jiecc 9.4.0 以降）それを `jiecc --run` に付ける。手動で jier を走らせるときも付ける（jier の `len` は DINT を返すので、OMRON の UINT を変換する `uint_to_dint(len(s))` が縮小になり、既定では止まる）。
- JiecUnit（v7.0.0 以降。今は v9.0.0）は、テストが終わると jier を `halt` で止める。`jiecc --run` の終了コードは、全テストが合格なら 0、失敗があれば 1 になる。`scripts/run_tests.py` は、終了コードと標準出力の集計行の両方で合否を判定する。
- `jiecc` の終了コードが 0 でも、出力に `error:` の行があれば失敗とみなす。手動でコンパイルや実行をした場合も、この行を確認する。
- すべてのテストファイルは jier で通す（CI の `run` ジョブが、全テストを jier で実行し、1 つでも失敗すると CI を失敗にする）。ライブラリのテストを 1 つにまとめるファイル（自分では `TEST_S` / `TEST_M` を定義せず、テストファイルを `{#include "..."}` するだけ。例: `test/container/test_container.iec`）は、まとめるファイルも実行するときは jier で実行しない（`SKIP run` と表示する）。新しいテストは、まとめるファイルではなく個別のテストファイルに書く。
- `scripts/run_tests.py` を変更したら、`python scripts/test_run_tests.py` を実行する。
- `.iec` を変更したら、`python scripts/lint.py` を実行し、`Lint passed.` と表示されることを確認する。キーワード・標準関数・型の名前の小文字、doc プラグマの書き方（`(*{doc ...}*)`）などを検査する（[CONTRIBUTING.md](CONTRIBUTING.md#規約の検査lint)）。
- 名前と型の規則（予約語・`p_` の接頭辞・可変長配列・構造体の戻り値・エイリアス型・POU 名の長さ・キーエンスの名前の制約）は、コンパイルした XML で検査する。`python scripts/run_tests.py --compile-only --output-dir out` の後に `python scripts/lint.py --xml-dir out` を実行する（CI の `compile` ジョブも行う）。
- ヘッダーのターゲットの宣言（`-t keyence` など）は、その開発環境で確かめたものだけにし、`src/<名前>/` と `test/<名前>/` で揃える（lint の `target-consistency`）。宣言を変えたら `python scripts/target_table.py --update` で README.md の表を作り直す。新しいファイルは omron だけを宣言する。
- 公開の POU を追加したら、テストを書く。`python scripts/pou_inventory.py --xml-dir out --check`（`run_tests.py --compile-only --output-dir out` の後）が、テストのない公開の POU を検出する。テストを書いたら、`scripts/pou_inventory_allow.txt` からその行を消す。
- 公開の POU・構造体の追加や削除、引数や doc プラグマの変更をしたら、`python scripts/api_reference.py --xml-dir out --update`（`run_tests.py --compile-only --output-dir out` の後）で `docs/api/` を作り直し、同じコミットに入れる。`docs/api/` は手で直さない。CI の `compile` ジョブが `--check` で確かめる。`scripts/api_reference.py` を変更したら、`python scripts/test_api_reference.py` を実行する。
- コメントと doc プラグマは英語（ASCII の文字だけ。`≈` は `~=`、`→` は `->` と書く）にする。lint の `doc-language`（エラー）が検出する。テストには `// Fact:` を書く。`// Fact:` のない既存のテストは `scripts/lint_baseline.json` に記録した分だけ許される。警告を通すために、この一覧に項目を足さない（CI が失敗にする）。直した警告は `python scripts/lint.py --update-baseline` で一覧から消す。

## 既知の落とし穴

- `scripts/run_tests.py` の `--max-cycles`（既定 2000）は、`halt` に届かないテストを止めるための上限である。`TEST_M`（複数の周期にわたるテスト）が使う周期数の合計がこれを超えると、集計行が出ずに失敗と判定される。1 周期の中で終わらない処理（無限ループなど）は、`--timeout`（既定 300 秒）で止まり、失敗になる。
- 1 つのテストファイルは、jier で単独で実行して 60 秒以内に終わるようにする（全件を並列で実行すると 2〜3 倍かかる。`--timeout` の既定 300 秒を超えると失敗になる）。`scripts/run_tests.py` は、run の行に各ファイルの秒数（`[12.3 s]`）を出す。60 秒を超えるファイルは、`{#ifdef _JIER}` で jier のときだけ処理を減らす（例: `test/random/test_random_distribution.iec` の標本の数。許容幅は減らした数で計算し直す）。PLC のターゲットでの処理は変えない。
- jier（`jiecc --run`）は、関数を呼び出す位置より前にその関数が定義されている必要がある。後ろで定義した関数を呼ぶと `UNDEFINED_SYMBOL` になる。定義の順序を入れ替えて対処する。前方宣言は、PLC メーカーの環境が対応していないので使わない。
- `//` で始まるコメント行の最初の語が `{#` の場合（例: `//   {#define NAME(...)`）、jiepp はそれをディレクティブとして解釈する。Jiecc 8.0.0（jiepp 1.0.0）ではエラー（PP30）になる。コメントの中にディレクティブの例を書くときは、`{` を付けない（`#define NAME(...)`）。
- Jiecc 9.2.0 以降では、POU の本体直下に ST の文を `{st}` / `{end}` なしで書く。POU の見出し（名前・戻り型など）の直後の行が `(`、`[`、`+`、`-`、文字列リテラルで始まる文だと、見出しの続きとして読まれる。その場合は、見出しの末尾に `;` を付ける。
- POU の本体直下では、宣言は書いた位置から有効になる。文の後ろで `var` を宣言した変数を、その文より前で使うと `UNDEFINED_SYMBOL` になる。pragma、`var` ブロック、入れ子の定義は、文のまとまりの区切りになる。
- `(*{doc ...}*)` プラグマの中にアポストロフィ（`'`）を書くと、jiepp が警告（PP29）を出す。アポストロフィを使わない言い回しにするか、`$27` と書く。
- Sysmac Studio（オムロン）は、`max` / `min` / `limit` の引数に関数の呼び出しを書くと（例: `max(scale, abs(x))`、`max(0, min(position, l))`）、「入力パラメータの型の組み合わせが不正です」でビルドを拒む。jiecc と jier では通るので、テストでは見つからない。内側の呼び出しを一時変数に入れてから渡す。lint の `omron-nested-minmax`（エラー）が検出する。
- Sysmac Studio（オムロン）は、非正規化数の実数リテラル（0 でなく、絶対値が `2.2250738585072014e-308` より小さいもの。例: `4.9406564584124654e-324`、`1e-310`）を「値が範囲外です」で拒む。テストで非正規化数が要るときは、実行時に正規化数から正確に計算する（例: 2^-1074 は `2.2250738585072014e-308 / 4503599627370496.0`、k × 2^-1074 はその `k.0` 倍）。lint の `omron-subnormal-literal`（エラー）が検出する。
- Sysmac Studio（オムロン）は、文の中の `1.79769313486231e308` を超える実数リテラル（例: 最大の LREAL の `1.7976931348623157e308`。`lreal#` を付けても、`e+308` と書いても、負号を付けても同じ）を「値が範囲外です」で拒む。jiecc と jier では通るので、テストでは見つからない。最大の LREAL は `JIEC_LREAL_MAX`（`src/sys.iec`）と書く。配列の初期値（`:= [1.7976931348623157e308, ...]`）は受け付ける。スカラーの変数の初期値は拒む。lint の `omron-overrange-literal`（エラー）が検出する。
- Sysmac Studio（オムロン）は、負の添字の範囲で宣言した配列（例: `array[-2..2] of lreal`）を「データ型名の配列の書式が不正です」で拒む。jiecc と jier では通るので、テストでは見つからない。下限が 0 でない配列のテストには、0 以上の範囲（`array[1..5]`・`array[3..6]` など）を使う。lint の `omron-negative-array-bound`（エラー）が検出する。
- Sysmac Studio（オムロン）は、配列の範囲を式（`array[0..N - 1]`。jiecc は計算せずに `10-1` と XML に出す）や 16 進（`array[16#00..16#7f]`）で書くと「データ型名の配列の書式が不正です」で拒む。個数で書く（`array[N]`。添字は 0 〜 N - 1）か、10 進の数で書く。lint の `omron-array-bound`（エラー。`--xml-dir` の検査）が検出する。
- Sysmac Studio（オムロン）は、文字列の変数の初期値に二重引用符（`"`）があると「初期値がデータ型に対して不正です」で拒む（文の中の文字列リテラルでは通る）。初期値では `$22` と書く。lint の `omron-initial-quote`（エラー。`--xml-dir` の検査）が検出する。
- Sysmac Studio（オムロン）のファンクションブロックは、`en` を宣言できず、`var_temp` を持てない（宣言した変数が未定義になる）。`eno` は、宣言しないと使えない。ファンクションブロックの前置きは `_PROLOGUE_OF_FUNCTION_BLOCK_()`（`eno` を出力変数として宣言する。関数用の `_PROLOGUE_OF_FUNCTION_()` は使わない）にし、本体の最初の文で `eno := true;` を実行する（出力変数は前回の値を保つ）。作業用の変数は `var` に宣言し、読む前に必ず代入する。lint の `omron-fb-en`・`omron-fb-temp`（エラー。`--xml-dir` の検査）が検出する。
- Sysmac Studio（オムロン）は、`text`（定義済みのキーワード）と、`fraction`・`limit` などの基本命令（標準関数を含む）の名前を、変数名にも構造体のメンバー名にも使えない。lint の `reserved-name`（エラー。`--xml-dir` の検査）が検出する。ほかにも使えない名前がありうるので、新しい名前は 2 語以上（`result_text`・`frac_part` など）にする。
- Sysmac Studio（オムロン）は、`eno` が偽で終わった関数の戻り値と出力を、呼び出し側の変数に書き込まない（`eno => ok` の `ok` だけが偽になり、ほかの変数は呼び出す前の値のまま）。jier は書き込むので、テストでは見つからない。テストでは、`eno` が偽の呼び出しの後に戻り値・出力を検証しない。ライブラリの中でも、`eno` が偽になりうる呼び出しの結果は、`eno` を確かめてから使う。
- Sysmac Studio（オムロン）は、関数の戻り値を呼び出しのたびに初期化しない。戻り値に代入せずに `return` すると（`eno` は真のまま）、前の呼び出しの値が返る。jier は偽・0 で始めるので、テストでは見つからない。失敗を偽で知らせる関数は、`return` の前に `名前 := false;` と必ず代入する（例: `src/container/stack/stack_template.iec` の `Stack_pop`）。lint の `omron-unassigned-result`（エラー）が、代入が 1 つも無いまま `return` する形を検出する（ある分岐でだけ代入する形は検出しない）。
- Sysmac Studio（オムロン）の `mid` は、文字列の終わりを越える範囲（位置 + 文字数 - 1 が長さを超える）でエラーになり、結果は定まらない。jier は短い文字列を返すので、テストでは見つからない。`mid` の前に長さを確かめる（例: `src/json/json_private.iec` の `private_json_is_literal`）。
- Sysmac Studio（オムロン）は、REAL の変数と `real#0.99999994` のような実数リテラルの等値比較を、LREAL で比べる（リテラルは REAL に丸められない）ので、一致しない。REAL の値の検証は、`real_to_lreal(f) = 0.9999999403953552` のように、LREAL に変換して、その REAL を正確に表す LREAL のリテラルと比べる。
- Sysmac Studio（オムロン）の `left`・`right`・`mid` の長さと位置は UINT で、DINT の式（`STRING_MAX_SIZE - 12`、DINT の変数など）を書くと「DINT から UINT への変換はできません」でビルドを拒む。jiecc と jier では通るので、テストでは見つからない。`dint_to_uint(...)` で包む（数値リテラルだけ、`len(s) - 1` のような UINT どうしの式は通る）。lint では検出しない。
- Sysmac Studio（オムロン）の `concat` は、文字列を 5 個までしか取らない（6 個以上は「指定された変数が多すぎます」）。2 つの文に分けるか `jiec_concat` を使う。lint の `omron-concat-args`（エラー）が検出する。変数の初期値に式（`1.0 / 3.0` など）は書けない（数値を書く）。`DtToDateStruct` の構造体は `DateStruct => parts` と出力で渡す。
