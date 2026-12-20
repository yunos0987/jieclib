# JiecLib 改善計画（未決事項）

## 結論

v4.0.0 の時点で立てた改善計画（PR-1〜PR-15）は、5.0.0 と 6.0.0 で実施した。実施した内容は CHANGELOG.md に、計画の全文は Git の履歴（`git log -- docs/roadmap.md`）にある。このファイルには、まだ決まっていない事項だけを残す。

| No. | 決めること | 今の扱い |
|---|---|---|
| D-1 | キーエンスの名前の制約（CONTRIBUTING.md「命名規則」）と、keyence の宣言のどちらを直すか | lint の `keyence-names` を警告にし、既存の 35 件を基準値で許している |

番号は、元の計画の番号のままである。D-2〜D-13 は決まり、実施した（D-9 は 7.0.0 に向けて `hex_nibble` を `private_hex_nibble` に変えた。D-10 は 2026-12-22 に、残っていた記号を ASCII に書き換え、lint の `doc-language` をエラーにした）。

D-1 の件数は、2026-11-27 に `develop`（7.0.0 に向けた変更の途中）の `scripts/lint_baseline.json` で数えた。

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

## 計画のうち、確かめていないこと

実施はしたが、確かめた記録がないものである。判断は要らない。

- 開発環境での実行（L3: Sysmac Studio のシミュレータ、L4: KV Studio）。README.md の「開発環境で確かめた結果」の表は、すべて「未確認（記録なし）」である。確かめたら、この表に書き足す。
- Release に XML の zip を添付する workflow（`.github/workflows/release.yml`）。元の計画では、フォークのリポジトリでの確認（成功と失敗の経路）と、Windows と Linux で XML が同じになるかの確認を行っていない。5.0.0 と 6.0.0 の Release に zip が付いたかは、このファイルを整理したときには確かめていない。
