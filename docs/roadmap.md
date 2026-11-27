# JiecLib 改善計画（未決事項）

## 結論

v4.0.0 の時点で立てた改善計画（PR-1〜PR-15）は、5.0.0 と 6.0.0 で実施した。実施した内容は CHANGELOG.md に、計画の全文は Git の履歴（`git log -- docs/roadmap.md`）にある。このファイルには、まだ決まっていない事項だけを残す。

| No. | 決めること | 今の扱い |
|---|---|---|
| D-1 | キーエンスの名前の制約（CONTRIBUTING.md「命名規則」）と、keyence の宣言のどちらを直すか | lint の `keyence-names` を警告にし、既存の 35 件を基準値で許している |
| D-9 | `hex_nibble` の名前を `private_hex_nibble` に変えるか。変えるなら、どの版で行うか | `scripts/pou_inventory_allow.txt` に「テストなしと認めた POU」として置いている |
| D-10 | 日本語で書かれた既存のコメントと doc プラグマを、どう扱うか | lint の `doc-language` を警告にし、既存の 1,056 件を基準値で許している |

番号は、元の計画の番号のままである（`scripts/pou_inventory_allow.txt` が「roadmap D-9」と書いている）。D-2〜D-8、D-11〜D-13 は決まり、実施した。

件数は、2026-11-26 に `develop`（6.0.0 の後）の `scripts/lint_baseline.json` で数えた。

## D-1: キーエンスの名前の制約と keyence の宣言

### 決めること

- CONTRIBUTING.md「命名規則」は、アルファベット 1 文字の要素名などを「キーエンス環境の制約」として禁止している。一方、keyence を宣言したファイルに、この規則に当たる名前がある。規則と宣言のどちらを直すか。
- 規則の「要素名」は、局所変数を含むか。

### 判断に要る事実

- `keyence-names` の基準値は 35 件で、すべて `src/string_lib/` の 22 個の関数にある。すべて 1 文字の名前である。`h` / `H` で始まる名前と、`^[rRtTcC]\d+$` の名前は 0 件である。
- 35 件のうち、入力の引数は 4 件（`String_at`・`String_charAt`・`String_asciiCharCodeAt` の `p`、`String_join` の `a`）で、残りの 31 件は局所変数（`var_temp`）である。入力の引数の名前を変えると、名前付きの呼び出し（`String_at(self:=s, p:=0)`）が壊れる。
- keyence を宣言しているライブラリは、container・random・string_lib の 3 つである（README.md「対応ターゲット」の表）。
- KV Studio で確かめた記録はない。README.md の「開発環境で確かめた結果」の表は、すべて「未確認（記録なし）」である。
- Jiecc のコンパイルは、ベンダーの名前の制約を検査しない。`-t keyence` のコンパイルが通ることは、KV Studio に取り込めることを意味しない。
- `keyence-names` は、keyence（または mitsubishi）を宣言したファイルの XML にだけ当てている（`scripts/lint_xml.py`）。omron だけを宣言したファイルの 1 文字の名前は、検査していない。

### 選択肢

先に、string_lib を KV Studio に取り込んで、テストを実行する（L4）。この確認は、KV Studio の環境を持つ作者が行う。その結果で、次のどれかを選ぶ。

| 結果 | 選択肢 | 影響 |
|---|---|---|
| 取り込めて、テストが通る | 規則が実際の制約より広い。CONTRIBUTING.md の規則を実際の制約に合わせて直し、`keyence-names` の規則も合わせる | 基準値の 35 件が消える。名前は変えない |
| 取り込めない（局所変数だけが原因） | 31 件の局所変数の名前を直す | 公開 API は変わらない |
| 取り込めない（引数も原因） | (a) 4 件の引数の名前も直す。(b) string_lib の keyence の宣言を外す | (a) は破壊的変更なので、メジャー版で行う。(b) は、README.md の表から keyence が消える |

どの場合も、結論が出たら `keyence-names` を警告からエラーに変え、基準値の節を空にする。

## D-9: `hex_nibble` の名前

### 決めること

`src/encoding/hex.iec` の `hex_nibble` を `private_hex_nibble` に変えるか。変えるなら、どの版で行うか。

### 判断に要る事実

- `hex_nibble` は、16 進の 1 文字を数値に変える内部の補助関数である。名前が `private_` で始まらないので、`scripts/pou_inventory.py` は公開の POU として数える。
- `src/encoding/` の 3 ファイル（`hex.iec`・`json_string.iec`・`percent.iec`）が呼んでいる。直接のテストはない。
- 元の計画の推奨は「変える。ただし次のメジャー版で行う」だった。その後、5.0.0 と 6.0.0 を出したが、名前は変えていない。
- 名前を変えると、`hex_nibble` を直接呼んでいる利用者のプログラムが壊れる。

### 選択肢

| 選択肢 | 作業 | 影響 |
|---|---|---|
| 名前を変える | 3 ファイルの定義と呼び出しを書き換え、`scripts/pou_inventory_allow.txt` の行を消し、CHANGELOG.md の「互換性に影響する変更」に書く | 破壊的変更。メジャー版で行う |
| 公開の関数として残す | テストを書き、`scripts/pou_inventory_allow.txt` の行を消す | 互換性は変わらない。補助関数が公開の API になる |
| 今のまま | なし | 「テストなしと認めた POU」に残り続ける |

## D-10: 既存の日本語のコメントと doc プラグマ

### 決めること

CONTRIBUTING.md「コーディングスタイル」は、コメントと doc プラグマを英語で書くと定めている。日本語で書かれた既存のものを、翻訳するか、今のまま基準値で管理するか。

### 判断に要る事実

- `doc-language` の基準値は 1,056 件である。`src/` が 889 件（72 ファイル）、`test/` が 167 件（19 ファイル）。
- `src/` の内訳は、stats 547、vector 94、linalg 92、hash 88、string_lib 45、bitset 15、encoding 4、math 4。`test/` の内訳は、stats 111、random 29、math 17、string_lib 10。
- 5.0.0 の時点では 1,138 件だった。その後の修正で減った。
- 新しいコードは、lint が英語を求める。基準値に項目を足す Pull Request は、CI の `lint-baseline` ジョブが失敗にする。そのため、件数は増えない。
- doc プラグマは、コンパイルした XML の `Documentation` に入り、開発環境で利用者が読む。
- 同じ仕組みで管理している `test-fact`（`// Fact:` のないテスト）の基準値は、206 件（61 ファイル）である。5.0.0 の時点では 273 件だった。

### 選択肢

| 選択肢 | 作業 | 影響 |
|---|---|---|
| 今のまま（元の計画の推奨） | なし。触ったファイルから少しずつ英語にする | 日本語が長く残る。英語の利用者は、stats などの説明を読めない |
| ライブラリごとに翻訳する | 件数の少ないライブラリ（math・encoding・bitset）から始め、stats を最後にする。直した分は `python scripts/lint.py --update-baseline` で一覧から消す | 動作は変わらない。XML の `Documentation` が変わる |
| 規約を緩めて、日本語を認める | CONTRIBUTING.md と lint の規則を変える | 新しいコードにも日本語が入る。英語の利用者が読めない |

## 計画のうち、確かめていないこと

実施はしたが、確かめた記録がないものである。判断は要らない。

- 開発環境での実行（L3: Sysmac Studio のシミュレータ、L4: KV Studio）。README.md の「開発環境で確かめた結果」の表は、すべて「未確認（記録なし）」である。確かめたら、この表に書き足す。
- Release に XML の zip を添付する workflow（`.github/workflows/release.yml`）。元の計画では、フォークのリポジトリでの確認（成功と失敗の経路）と、Windows と Linux で XML が同じになるかの確認を行っていない。5.0.0 と 6.0.0 の Release に zip が付いたかは、このファイルを整理したときには確かめていない。
