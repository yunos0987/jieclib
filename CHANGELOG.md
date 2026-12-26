# 変更履歴 / Changelog

このファイルは、3.4.0 以降の変更を記録します。それ以前の変更は、Git のタグ（`v1.2.0` 〜 `v3.2.0`）と GitHub のリリース・Pull Request（https://github.com/yunos0987/jieclib）を参照してください。

## [Unreleased]

## [10.0.0] - 2026-12-26

### 互換性に影響する変更 / Breaking changes

- json の `JsonWriter_t`（`src/json/writer.iec`）のメンバー `text` を `json_text` に変えました。Sysmac Studio は、`text` を定義済みのキーワードとして、構造体のメンバー名に使うことを拒みます（json はビルドできませんでした）。メンバーを直接読んでいるプログラムは、`Json_writerText` を使うか、名前を変えてください。
- control（`Control_pid`・`Control_ramp`）と signal（`Signal_lowPass`・`Signal_rateLimiter`・`Signal_hysteresis`・`Signal_movingAverage`・`Signal_median`）のファンクションブロックから、入力 `en` が無くなりました。Sysmac Studio は、ファンクションブロックが `en` を宣言することを拒みます（これらはビルドできませんでした）。`en := ...` を渡している呼び出し（jiecc・jier で使っている場合）は、その引数を消し、呼び出すかどうかを `if` で決めてください。出力 `eno` は残ります。

### 追加 / Added

- `src/sys.iec` に、ファンクションブロックの前置きのマクロ `_PROLOGUE_OF_FUNCTION_BLOCK_()` を足しました（`eno` を出力変数として宣言します）。
- `src/sys.iec` に、マクロ `JIEC_LREAL_MAX`（最大の LREAL。`(lreal#8.9884656743115785e307 * lreal#2.0)`）を足しました。Sysmac Studio が文の中の最大の LREAL のリテラルを拒むので、その代わりに使います。
- ringbuffer（`src/container/ringbuffer/ringbuffer_template.iec`）に、`len`（要素の数）・`empty`・`full`・`clear`（すべて消す）・`peek`（最も古い要素を取り出さずに読む）・`get`（古い方から数えた位置の要素を取り出さずに読む）を足しました。これまでは、要素の数を `w_idx - r_idx` で自分で計算し、中の要素は取り出さないと読めませんでした。`peek` は空のとき、`get` は位置が範囲外のとき `false` を返します（`eno` は変えません）。初期化していないリングバッファでは `eno` を偽にします。
- array（`src/array/search_template.iec`）に、`Array_is_sorted_<型>`（昇順に並んでいるか）と `Array_binary_search_<型>`（昇順に並んだ配列の二分探索）を足しました（`lreal` と `dint`）。`Array_binary_search_<型>` は、値以上の最初の要素のインデックスを返し、見つかったかを出力 `found` で返します。見つからないときの結果は、順序を保って挿入できる位置です。これまでは、並べ替えた配列でも `Array_index_of_<型>` で先頭から順に探すしかありませんでした。
- hash（`src/hash/crc16.iec`）に、`CRC16_arc`（CRC-16/ARC。CRC-16/IBM とも呼ぶ。多項式 16#8005 の反転、初期値 0。`123456789` の CRC は 16#BB3D）と `CRC16_kermit`（CRC-16/KERMIT。CRC-16/CCITT とも呼ぶ。多項式 16#1021 の反転、初期値 0。`123456789` の CRC は 16#2189）を足しました。引数は、ほかの `CRC16_*` と同じです（`offset`・`length`・`crc_init`）。
- signal（`src/signal/signal.iec`）に、`Signal_scale`（線形のスケーリング。入力の範囲を出力の範囲に写す。`clamp := true` で出力の範囲に制限する。`in_low` は `out_low`、`in_high` は `out_high` をちょうど返す）と、`Signal_debounce`（チャタリングの除去。入力が `on_delay` 秒オンを続けたらオン、`off_delay` 秒オフを続けたらオフにするファンクションブロック。周期は `sample_time` で受け取る）を足しました。`Signal_debounce` は、時間を秒の積算ではなく呼び出しの回数で数えます（`sample_time` が 0.1、`on_delay` が 0.8 なら 8 回目の呼び出しでオンになります）。
- hash に、CRC-8 の `CRC8_smbus`（CRC-8/SMBUS。SMBus・PMBus の PEC。多項式 16#07、初期値 0。`123456789` の CRC は 16#F4）・`CRC8_maxim`（CRC-8/MAXIM-DOW。1-Wire。多項式 16#31 の反転、初期値 0。16#A1）・`CRC8_j1850`（CRC-8/SAE-J1850。多項式 16#1D、初期値 16#FF、最後に 16#FF と XOR。16#4B）・`CRC8_nrsc5`（CRC-8/NRSC-5。Sensirion の I2C センサーの CRC。多項式 16#31、初期値 16#FF。16#F7）を足しました（`src/hash/crc8.iec`）。引数は `CRC16_*` と同じです（`offset`・`length`・`crc_init`）。`CRC8_j1850` も、前の配列の結果をそのまま `crc_init` に渡せます（`crc_init` の既定値は 0）。
- hash に、HMAC-SHA256（RFC 2104）の `HMAC_SHA256_string`（鍵とメッセージが ASCII の文字列）と `HMAC_SHA256_bytes`（鍵とメッセージがバイト配列。`key_length`・`offset`・`length` を指定できる）を足しました（`src/hash/hmac.iec`）。結果は、64 桁の 16 進の文字列（小文字）です。64 バイトを超える鍵は、RFC のとおり SHA-256 のダイジェストに置き換えます。作業用の配列は、メッセージの長さ（32 未満なら 32）+ 136 個以上が要ります（鍵が 64 バイトを超えるときは、鍵の長さ + 72 個以上も要ります）。`src/hash/sha256.iec` は、ダイジェストを 8 個の `dword` で返す内部の関数（`private_SHA256_words`）に計算を移しました。`SHA256_string`・`SHA256_bytes` の引数と結果は変わりません。
- datetime に、書式を指定して DT を文字列にする `DateTime_format` を足しました（`src/datetime/format.iec`。`datetime.iec` から取り込みます）。書式は strftime と同じ書き方で、`%Y`・`%y`・`%m`・`%d`・`%H`・`%M`・`%S`・`%f`（マイクロ秒）・`%3f`・`%6f`・`%9f`・`%j`（年内の日）・`%u`（曜日。月曜 1〜日曜 7）・`%%` を置き換え、ほかの文字はそのまま写します（例: `log_%y%m%d_%H%M%S.csv` は `log_261202_093000.csv`）。これ以外の `%` と、結果が `STRING_MAX_SIZE - 1` 文字を超えるときはエラーです。これまでは、ISO 8601 の形（`DateTime_toIso8601`）以外は、`DateTime_split` の結果を自分でつなぐしかありませんでした。
- math に、`Math_wrap`（値を `low_limit` 以上 `high_limit` 未満に周期的に折り返す。角度・回転軸の位置に使う。`src/math/wrap.iec`）・`Math_deadband`（不感帯。帯の外は `half_width` だけ 0 に寄せる。`deadband.iec`）・`Math_inverseLerp`（`Math_lerp` の逆。`inverse_lerp.iec`）・`Math_degToRad`・`Math_radToDeg`（度とラジアンの変換。`deg_to_rad.iec`・`rad_to_deg.iec`）を足しました。`Math_wrap` は、値と下限の余りを `Math_fmod` で正確に求めるので、大きい値でも結果がずれません（`Math_wrap(1.0e17, 0.0, 360.0)` は 280.0）。`Math_wrap` は `high_limit` が `low_limit` 以下か、範囲の幅が LREAL に収まらないとき、`Math_deadband` は `half_width` が負、`Math_inverseLerp` は 2 つの値が等しいときエラーです。
- interp に、形を保つ滑らかな補間の `Interp_pchip1d` を足しました（PCHIP。Fritsch と Butland の傾きを使う区分的 3 次エルミート補間。MATLAB の `pchip`・SciPy の `PchipInterpolator` と同じ方法）。すべての点を通り、傾きが連続し、3 次スプラインのように行き過ぎません（点が増加する区間では増加します）。引数は `Interp_linear1d` と同じで、作業用の配列は要りません。範囲外は、`extrapolate` が真なら端の点の傾きの直線で延長します。
- stats に、管理図の管理限界を計算する `Stats_xbar_r_limits`（X-bar 管理図と R 管理図。群の大きさは 2〜10、係数 A2・D3・D4）と `Stats_imr_limits`（個々の値と移動範囲の管理図。係数 2.66 と 3.267）、指数加重移動平均の `Stats_ewma` を足しました（`src/stats/quality/control_chart.iec`）。管理限界は出力で返します（中心線・下限・上限）。値の数が群の大きさの倍数でないとき、群が 2 つ未満のときなどはエラーです。
- stats に、ヒストグラムの `Stats_histogram` を足しました（`src/stats/descriptive/histogram.iec`）。範囲を等しい幅の区間に分けて個数を数えます（区間の数は、結果を受け取る配列 `bin_counts` の要素数）。区間の境界の値は上の区間に、上限の値は最後の区間に入れます（`numpy.histogram` と同じ）。割り算の丸めで隣の区間に入らないよう、区間の境界と比べて直します。範囲の外の個数は、出力 `below_count`・`above_count` で返します。範囲の幅（`high_limit - low_limit`）が LREAL に収まらないときはエラーです。
- container に、優先度つきキューのテンプレート priorityqueue を足しました（`src/container/priorityqueue/priorityqueue_template.iec`。固定長の配列の 2 分ヒープ）。`init`・`push`・`pop`・`peek`・`len`・`empty`・`full`・`clear`・`copy` を生成します。`pop` は、入れた順に関係なく最も小さい要素から取り出します。取り出す順は `PriorityQueueLessFunction` で変えられます（大きい値から、構造体の優先度のメンバーで、など）。満杯の `push` と空の `pop`・`peek` は、ほかのコンテナと同じく `false` を返し、`eno` は変えません。順序が同じ要素どうしを取り出す順は決まっていません。
- control に、`Control_onOff`（二位置制御。目標値の上下に幅 `band_width` のヒステリシス。`cooling_mode` で加熱・冷却を選ぶ）と `Control_timeProportional`（時間比例出力。`cycle_time` 秒の周期のうち `duty_percent` % の間だけオンにする。`Control_pid` の出力でヒーターの SSR を動かすのに使う。`min_pulse` より短いオン・オフは出さない）を足しました。`Control_timeProportional` は、時間を秒の積算ではなく呼び出しの回数で数えます（0.1 を 10 回足しても 1.0 にならないため）。どちらも、`reset` が真の間は出力をオフにします。`Control_timeProportional` は、`reset` が偽に戻った最初の呼び出しから新しい周期を始めます。
- stats に、工程能力指数の `Stats_cp`（Cp = (usl - lsl) / 6s）と `Stats_cpk`（Cpk = min((usl - 平均) / 3s, (平均 - lsl) / 3s)）を足しました（`src/stats/quality/process_capability.iec`）。s は、使う値すべての標本標準偏差です（この計算を Pp・Ppk と呼ぶ文献もあります）。値が 2 個未満、`usl` が `lsl` 以下、すべての値が等しいときはエラーです。

### 修正 / Fixed

- stack（`src/container/stack/stack_template.iec`）の `push`・`pop`・`peek` が、Sysmac Studio で、満杯・空のときに真を返すことがあったのを直しました。失敗のときに戻り値へ代入せずに戻っていました。Sysmac Studio は関数の戻り値を呼び出しのたびに初期化しないので、前の呼び出しの値（真）が返ります（jiecc と jier では偽が返ります）。失敗のときに偽を代入するようにしました。スタックの中身は、これまでも変わっていません。
- json の読み取り（`Json_exists`・`Json_isNull`・`Json_validate` など）が、Sysmac Studio で一部の文字列を誤って判定していたのを直しました（`null` だけの文字列を不正とする、`{"a": xx}`・`{"a": nul}` のような不正な値を誤りにしない）。`true`・`false`・`null` の判定（`src/json/json_private.iec` の `private_json_is_literal`）が、文字列の終わりを越えて `mid` を呼んでいました。Sysmac Studio の `mid` は範囲外でエラーになり、結果が定まりません（jiecc と jier では通ります）。`mid` の前に長さを確かめるようにしました。
- datetime の `DateTime_fromIso8601` の説明を直しました。誤りのとき、出力 `offset_minutes`・`has_offset` は使えません（Sysmac Studio は、`eno` が偽の呼び出しの戻り値と出力を、呼び出し側の変数に書き込みません）。README の「JiecLib に含まれるライブラリ」に、すべてのライブラリに当てはまる注意として書きました。テスト（datetime・stats）から、`eno` が偽の後に戻り値・出力を検証していた行を外しました。random のテストの REAL の等値比較は、LREAL に変換して比べるようにしました。
- 戻り値の説明の「エラーのときは 0」（`0 on an error`）を、「エラーのときは使わない」に直しました（array の `Array_copy_<型>`、stats のカイ二乗分布・t 分布・一様分布・二項分布・ポアソン分布・特殊関数・`Stats_p_value_chi_square_right` の 26 か所）。Sysmac Studio は、`eno` が偽の呼び出しの戻り値を呼び出し側の変数に書き込まないので、呼び出し側には 0 ではなく、呼び出す前の値が残ります。関数の動きは変わりません。
- 起こらないエラーを書いていた説明（`@error`）を消しました: array の `Array_min_*`・`Array_max_*`・`Array_min_index_*`・`Array_max_index_*`（配列は必ず 1 つ以上の要素を持つ）、stats の `Stats_sum_acc`・`Stats_kahan_sum`・`Stats_p_value_normal_two_tailed`、string_lib の `String_asciiCharCodeAt`（`@error None.`）。`Stats_sum_and_count` の説明は、実際の条件（`x` が正規の配列でない）に直しました。動作は変えていません。
- signal の `Signal_deadband` の説明の「エラーのとき結果は 0.0」を、「エラーのときは使わない」に直しました。
- README の interp の使用例の変数名 `limit` を `output_limit` に変えました（Sysmac Studio は、標準関数の名前の `limit` を変数名に使えません）。`Interp_linear1d`・`Interp_linear2d` の説明の「エラーのとき結果は 0.0」も、「エラーのときは使わない」に直しました。
- 最大の LREAL（`1.7976931348623157e308`）のリテラルを文の中に書いていた箇所を、`JIEC_LREAL_MAX` に置き換えました。Sysmac Studio は、文の中の `1.79769313486231e308` を超える実数リテラルを「値が範囲外です」で拒むので、これらのライブラリはビルドできませんでした（jiecc と jier では通ります）。対象は、bytes（`src/bytes/ieee754.iec`）・convert（`src/convert/convert_private.iec`。json も使います）・linalg（`qr.iec`・`svd.iec`・`eigenvalue.iec`・`properties.iec`・`iterative.iec`・`least_squares.iec`）・random（`src/random/real_in_range_template.iec`）・vector（`dot.iec`・`norms.iec`）です。`JIEC_LREAL_MAX` は `(lreal#8.9884656743115785e307 * lreal#2.0)` で、値は正確に最大の LREAL です（1 つ目の因子は最大の LREAL の半分）。判定の結果は変わりません。convert・math・stats・vector のテストの同じリテラルも置き換えました。
- 変数名 `text` と `fraction` を、`result_text` と `frac_part` に変えました（convert の `Convert_lrealToFixed`・`Convert_lrealToGeneral`、datetime の `DateTime_toIso8601`、math の `Math_roundHalfEven`、random の `*_nextRealInRange`。どれも内部の変数で、引数は変わりません）。Sysmac Studio は、この 2 つの名前を変数名に使うことを拒みます。random の `*_nextIntInRange` の内部の変数 `limit`（標準関数の名前）も `accept_limit` に変えました。
- datetime を Sysmac Studio でビルドできるようにしました。`DtToDateStruct` の構造体を出力（`DateStruct => parts`）で渡すようにし（`src/datetime/calendar.iec`）、`DateTime_toIso8601` の 6 個の文字列の `concat` を 2 つの文に分けました（Sysmac Studio の `concat` は 5 個まで）。
- control（`Control_pid`・`Control_ramp`）と signal（`Signal_lowPass`・`Signal_rateLimiter`・`Signal_hysteresis`・`Signal_movingAverage`・`Signal_median`）のファンクションブロックを、Sysmac Studio でビルドできるようにしました。これまでは、`en` を宣言していること（「EN はファンクションブロックの変数名に使えません」）と、`var_temp` を使っていること（宣言した変数が未定義になる）で、ビルドできませんでした。前置きを `_PROLOGUE_OF_FUNCTION_BLOCK_()`（`eno` だけを出力変数として宣言する）に変え、本体の最初の文で `eno := true;` を実行し、作業用の変数を `var` に移しました。入力・出力と計算の結果は変わりません（`en` の入力は無くなります）。
- string_lib の `String_asciiCharCodeAt`（`src/string_lib/equivalence.iec`）と convert（`src/convert/convert_private.iec`）で、ASCII の表の初期値の二重引用符を `$22` に変えました。Sysmac Studio は、文字列の変数の初期値に二重引用符があると「初期値がデータ型に対して不正です」で拒むので、string_lib と、それを使うライブラリ（container・convert・json など）はビルドできませんでした。表の内容は変わりません。
- string_lib の `String_fromAsciiCharCode1`（`src/string_lib/string_lib.iec`）で、表の配列の範囲を `array[16#00..16#7f]` から `array[0..127]` に変えました。Sysmac Studio は、16 進で書いた範囲を「データ型名の配列の書式が不正です」で拒みます。
- signal の `SignalMovingAverage`（`src/signal/moving_average_template.iec`）と `SignalMedian`（`src/signal/median_template.iec`）で、内部の配列の宣言を `array[0..容量 - 1]` から `array[容量]` に変えました。範囲に式を書くと、XML の配列の上限が計算されずに `10-1` のように出力され、Sysmac Studio が「データ型名の配列の書式が不正です」でビルドを拒みます（jiecc と jier では通ります）。要素の数と添字の範囲（0 〜 容量 - 1）は変わりません。`samples/ringbuffer_recent_values` と `test/bytes/test_ieee754.iec` の同じ書き方も直しました。

### その他 / Other

- jiepp 1.8.0 を同梱する Jiecc 9.14.0 と、jiepp 1.10.0 を同梱する Jiecc 9.16.0（Windows）で、`scripts/run_tests.py` のすべての検査が通ることを確かめました。Jiecc 9.6.0、9.8.0、9.10.0 では、この版を確かめていません。
- CI が取得する Jiecc の版を 9.16.0 にしました（Releases の zip もこの版で作ります）。
- エラーの条件が doc プラグマにあるのに、どのテストも `eno` が偽になることを確かめていなかった公開関数 78 個に、テストを足しました（vector 16、linalg 15、stats 41、json 3、random 2、string_lib 1）。`test/vector/test_errors.iec`・`test/linalg/test_errors.iec`・`test/stats/test_errors.iec` と、json・random・string_lib の既存のテストファイルです。下限が 0 でない配列、大きさの合わない配列、配列より大きい `n`、範囲外の分布のパラメータなどを渡します。ライブラリのコードは変えていません。
- API リファレンス `docs/api/`（ライブラリごとに 1 ページ）を足しました。`scripts/api_reference.py` が、コンパイルした XML の doc プラグマ・引数・型・既定値から作ります。CI の `compile` ジョブが、doc プラグマとの一致を確かめます（`--check`）。
- lint に `omron-concat-args`（エラー。`concat` に 6 個以上の文字列を渡す）を足しました。`reserved-name` に `text`・`fraction` と標準関数の名前（`limit` など）を足し、プログラム（テスト）の変数も検査するようにしました。
- lint（`--xml-dir` の検査）に、`omron-fb-en`（エラー。ファンクションブロックが `en` を宣言する）と `omron-fb-temp`（エラー。ファンクションブロックに `var_temp` がある）を足しました。
- lint（`--xml-dir` の検査）に、`omron-array-bound`（エラー。配列の範囲が XML で 0 以上の 10 進数でない）と `omron-initial-quote`（エラー。文字列の変数の初期値に二重引用符がある）を足しました。プログラム（テスト）の変数と、構造体のメンバーも検査します。
- lint に `omron-unassigned-result`（エラー）を足しました。戻り値に 1 度も代入しないまま `return` する関数を検出します（Sysmac Studio は戻り値を呼び出しのたびに初期化しないので、前の呼び出しの値が返る）。`eno := false` の直後の `return` は対象外です。テンプレートの関数（名前に `@@` を含む）も検査します。
- `.gitattributes` を足し、すべてのテキストファイルを作業ツリーでも LF にしました（Windows でも同じ）。生成物（`docs/api/`・README の表）をバイト単位で比べる検査が、改行の変換で失敗しないようにするためです。CI の Windows のジョブは、サブモジュール（`vendor/jiecunit`）も LF で取り出します。
- lint の `--check-baseline-against` は、比較元の基準値にだけある、今は警告でない規則（エラーに変えた `doc-language` など）の節を無視します。これまでは「unknown warning rule」で失敗しました。
- lint に `omron-overrange-literal`（エラー）を足しました。文の中の `1.79769313486231e308` を超える実数リテラルを検出します（`[ ]` の中の、配列の初期値のリテラルは検出しません）。
- lint に `omron-negative-array-bound`（エラー）を足しました。負の添字の範囲で宣言した配列（`array[-2..2] of lreal` など）を検出します。Sysmac Studio は、この宣言を「データ型名の配列の書式が不正です」で拒みます（jiecc と jier では通ります）。`test/stats/sequences/test_sort_select.iec` の、正規でない配列（下限が 0 でない）のテストは、`array[-2..2]` を `array[1..5]` に変えました。
- `src/` と `test/` のコメントと doc プラグマに残っていた ASCII 以外の記号を、ASCII に書き換えました（17 ファイル。`≈` は `~=`、`→` は `->`、`λ` は `lambda`、`π` は `pi`、`∞` は `inf`、範囲の `–` は `-`。コメントにしてあるテストの絵文字は `<U+2B05>` のようにコードポイントで書きました）。コードは変えていません。コンパイルした XML の `Documentation` では、`src/bitset/bitset.iec` の範囲の表記（`0–31` が `0-31`）が変わります。テストのデータとして文字列に書いた日本語は、そのままです。
- lint の `doc-language` を、警告からエラーにしました。基準値（`scripts/lint_baseline.json`）の 160 件が 0 件になったので、節を消しました。コメントと doc プラグマに ASCII 以外の文字を書くと、lint が失敗します。

## [9.0.0] - 2026-12-19

### 互換性に影響する変更 / Breaking changes

- `Stats_linear_regression`（`src/stats/regression/linear_regression.iec`）で、x の分散が 0 のときだけをエラーにしました。これまでは、分散が 1e-15 未満をエラーにしていたので、値の小さい x（x = [0, 1e-8, 2e-8]、y = [0, 1, 2] で傾き 1e8）をエラーにしていました。`r_squared` も、全平方和が 0 より大きければ計算します。これまでは 1e-15 以下で 0 にしていたので、値の小さい y（x = [0, 1, 2]、y = [0, 1e-8, 2e-8]）で、完全に当てはまるのに 0 を `eno = true` で返していました。y が定数（全平方和が 0）のときの `r_squared` は、これまでどおり 0 です（doc に書きました）。
- `Stats_pearson`（`src/stats/descriptive/correlation.iec`）で、x か y の標準偏差が 0 のときだけをエラーにしました。これまでは 1e-15 未満をエラーにしていたので、定数でない値の小さい標本（x = y = [0, 1e-16]、r = 1）をエラーにしていました。`Stats_pearson` を使う `Stats_test_pearson_correlation`（`src/stats/regression/correlation_tests.iec`）も同じです。
- `Stats_pearson`（x と y）と `Stats_linear_regression`（x）で、使う要素がすべて等しい（定数の）ときを、標準偏差・分散を計算する前に、許容幅なしの比較でエラーにしました。平均が丸められる定数のデータ（[0.1, 0.1, 0.1] など）は、標準偏差・分散がちょうど 0 にならないためです。上の 2 項目で 0 との比較にしたので、この検査がないと、`Stats_pearson` が x = y = [0.1, 0.1, 0.1] で 1.0000000000000002 を、`Stats_linear_regression` が x = [0.1, 0.1, 0.1] で傾き 0 を、どちらも `eno = true` で返していました。標準偏差・分散が 0 のときのエラーも残しています。
- `Stats_coefficient_of_variation`（`src/stats/descriptive/cv.iec`）で、平均が 0 のときだけをエラーにしました。これまでは平均の絶対値が 1e-15 未満をエラーにしていたので、値の小さいデータ（[1e-16, 2e-16, 3e-16] で 0.408…）をエラーにしていました。これを使う `Stats_relative_stddev` と `coefficientOfVariation`（`src/stats/stats.iec`）も同じです。
- `Stats_covariance`（`src/stats/descriptive/covariance.iec`）で、`n` が負（全要素。既定の -1）のとき、x と y の長さが違えばエラーにしました。これまでは、x が y より短いと、x の長さだけ y の先頭を黙って使っていました（x が 3 個、y が 5 個で `eno = true`。x が長いときは、もともとエラーでした）。`Stats_pearson`・`Stats_weighted_mean` など、2 つの標本を取るほかの関数に合わせました。`n` を指定したときは、これまでどおり両方の先頭 n 個を使います。
- `Stats_sorted_copy`（`src/stats/sequences/sort_select.iec`）で、`data` か `sorted` が正規の配列（下限 0）でないときをエラーにしました。これまでは検査がなく、`array[-2..2]` の `data` で、添字 0 から後ろの 3 個だけを写して並べ、`eno = true` を返していました（doc では、正規の配列でなければエラーでした）。
- `Stats_cohens_d`・`Stats_hedges_g`（`src/stats/inference/effect_size/effect_size.iec`）で、プールした標準偏差が小さいときのエラーを、絶対値の 1e-15 未満から、ちょうど 0 のときと、両方の群のすべての値が等しい（そのまま比べて）ときだけにしました。これまでは、値の小さい定数でない群（x = [0, 1e-16]、y = [1e-16, 2e-16] など。d = -√2）をエラーにしていました。効果量は値の尺度によらないので、小さい値でも結果を返します。すべての値が等しい群どうし（[0.1, 0.1, 0.1] のように、平均が丸められて標準偏差が 0 にならないものも）は、これまでどおりエラーです。
- `Stats_cohens_d`・`Stats_hedges_g` で、`n_x` または `n_y` が 0 のときをエラーにしました。これまでは、0 と負の値（-5 など）を全要素として扱っていました。負の値は、ほかの `src/stats/` の関数と同じく全要素を使います。
- `Stats_t_test_1samp`・`Stats_t_test_ind`・`Stats_t_test_paired`（`src/stats/inference/tests/t_tests.iec`）で、標準誤差によるエラーを、絶対値の 1e-15 未満から、ちょうど 0 のときと、すべての値（`Stats_t_test_ind` は両方の群の値、`Stats_t_test_paired` は差 x - y）が等しいときだけにしました。これまでは、値の小さいデータ（[0, 1e-16, 2e-16] など。t = √3）をエラーにしていました。すべての値が等しいデータは、これまでどおりエラーです。`Stats_t_test_ind` の Welch（`equal_var = false`）の自由度は、2 つの項を大きい方で割ってから 2 乗するので、分散が 1e-200 ほどのデータ（`x = [0, 1e-100]`、`y = [1e-100, 3e-100]`）でも 2 乗が 0 にならず、同じ自由度（約 1.47）を返します。
- `Stats_uniform_mean`・`Stats_uniform_variance`（b <= a）、`Stats_binomial_mean`・`Stats_binomial_variance`（n < 0、p < 0、p > 1）、`Stats_poisson_mean`・`Stats_poisson_variance`（lambda < 0）で、不正なパラメータをエラー（`eno = false`、結果 0）にしました。同じ分布のほかの関数と同じ検査です。これまでは、doc ではエラーでしたが、検査をせずに計算した値を `eno = true` で返していました（`Stats_uniform_mean(a := 2, b := 1)` は 1.5 など）。
- `Stats_exponential_ppf`（`src/stats/distributions/continuous/exponential.iec`）で、p = 1 の結果を、固定の 1e10 から -ln(2^-53) / lambda（= 36.7368005696771 / lambda。1 より小さい最大の LREAL の p での分位点）にしました。これまでは、lambda によらず 1e10 を返していたので、lambda が小さいと p < 1 の結果より小さくなっていました（lambda = 1e-12 で、p = 0.999999 の 1.38e13 に対して 1e10）。
- `Stats_chi_square_independence`（`src/stats/inference/tests/chi_square_tests.iec`）で、表の総和が 0 のとき（すべて 0 の表など）をエラーにしました。これまでは、期待度数を 0 で割っていました（jier では DIVISION_BY_ZERO で止まり、PLC では NaN から統計量 0、p = 1 を `eno = true` で返していました）。
- `Stats_normal_ppf`（`src/stats/distributions/continuous/normal.iec`）で、p が NaN のときをエラーにしました。これまでは、範囲の検査を通って NaN を `eno = true` で返していました。
- `Vector_elementwise_div`（`src/vector/arithmetic.iec`）で、エラーにする割る数を、絶対値が 1e-15 未満から、ちょうど 0 だけにしました。これまでは、0 でない小さい割る数（`b = [2, 1e-16]` など）をエラーにしていました（1 / 1e-16 = 1e16 は有限です）。また、b のすべての要素を先に調べてから result に書くようにしました。これまでは、0 の割る数より前の要素を result に書いてから `eno = false` を返していました。
- `Vector_cross_product_unit`（`src/vector/dot.iec`）で、エラーにするのを、外積の大きさが 1e-15 未満のときから、外積がちょうど 0（平行、または a か b が零ベクトル）のときだけにしました。これまでは、小さい直交ベクトル（`[1e-8, 0, 0]` と `[0, 1e-8, 0]` など）をエラーにしていました。成分の指数を積と分けて扱って外積を計算するので（成分を 2 の 600 乗の段で分け、積があふれも下位桁あふれもしないようにします）、大きいベクトル（`[1e160, 0, 0]` と `[0, 1e160, 0]` など）で NaN を `eno = true` で返すこともなくなりました。大きさの大きく違う成分が混ざっても正しい向きを返します（`[1e200, 1e-200, 0]` と `[1e200, 0, 0]` で `[0, 0, -1]`）。エラーのときは result を変えません。丸めの範囲でだけ平行なベクトル（`[0.1, 0.2, 0.3]` と `[0.3, 0.6, 0.9]` など）は、外積がちょうど 0 にならないのでエラーにならず、返す向きは丸めの誤差で決まります（これまでは 1e-15 の判定でエラーでした）。平行に近い入力がありうるときは、`Vector_cross_product_magnitude` の結果を自分の許容幅と比べてください（doc に書きました）。
- `Matrix_qr_decompose`（`src/linalg/decomposition/qr.iec`）で、列ごとに最大の要素の絶対値で割ってから直交化するようにしました。これまでは、列のノルムの 2 乗が下位桁あふれ（`[[1e-170]]`）や桁あふれ（`diag(1e200, 1e200)`）を起こし、正則な行列を特異としてエラーにしていました。8.0.0 で入れた相対的な特異の判定は変えていません。
- `Matrix_solve_least_squares`（`src/linalg/solve/least_squares.iec`）で、b の要素の指数を積と分けて扱うようにしました（要素を 2 の 600 乗の段で分け、段ごとに解いて足します）。これまでは、aᵀb が途中であふれ、解が有限の LREAL に収まる場合（a = [[1], [1]]、b = [1e308, 1e308] で x = 1e308）もエラーにしていました。b に大きさの大きく違う要素が混ざっても、小さい要素を落としません（a = [[0], [1e-200]]、b = [1e200, 1e-200] で x = 1）。a が非正規化数ほど小さく解が有限のとき（a = [[2^-1024], [2^-1024]]、b = [0.2, 0] で x = 0.1 × 2^1024）も解を返します。
- `String_lastIndexOf`（`src/string_lib/string_lib.iec`）で、`position` が負のときは 0 の位置から探すようにしました（JavaScript の `String.prototype.lastIndexOf` と同じです）。これまでは、空でない検索文字列で `position` が負のとき、必ず -1 を返していました（`String_lastIndexOf('hello', 'h', -1)` は、これからは 0 です）。0 の位置にない検索文字列は、これまでどおり -1 です。
- `String_repeat`・`String_padStart`・`String_padEnd`（`src/string_lib/string_lib.iec`）の結果を、`STRING_MAX_SIZE` - 1 文字までにしました（OMRON では STRING の大きさに終端の文字が入るので、どのターゲットでも収まる長さです。`jiec_quote` と同じです）。長い結果は、その長さで切ります（最後の 1 回分は途中で切れることがあります）。`eno` は true のままです。`String_padStart`・`String_padEnd` は、`targetLength` が `STRING_MAX_SIZE` - 1 より大きいとき、`STRING_MAX_SIZE` - 1 とみなします。jier・KEYENCE など、`STRING_MAX_SIZE` 文字ちょうどの結果を返していたターゲットでは、その結果が 1 文字短くなります。
- JSON の組み立て（`src/json/writer.iec` の `Json_addString` などと、内部の `private_json_escape`）で、テキストの長さの上限を `STRING_MAX_SIZE` 文字から `STRING_MAX_SIZE` - 1 文字にしました（`jiec_quote` と同じく、STRING に収まる最も長い文字列です。OMRON では、STRING の大きさに終端の文字が含まれます）。これまでは、ちょうど `STRING_MAX_SIZE` 文字のテキストを受け付けていたので、OMRON では最後の文字（閉じの `"`・`}`・`]` など）が切れたまま `eno = true` になり、正しくない JSON を返していました。jier などでは、受け付ける長さが 1 文字短くなります。
- `LCG_nextFloat`・`Xorshift32_nextFloat`・`MersenneTwister_nextFloat`（`src/random/`）が、1.0 を返さないようにしました。生成器の出力が 2^32 - 128 以上のとき、REAL への丸めで 1.0 になっていました（doc は [0.0, 1.0) です）。そのときは、1.0 より小さい最大の REAL（1 - 2^-24 = 0.99999994）を返します。それ以外の値は変わりません。
- `<接頭辞>_nextRealInRange`（`src/random/real_in_range_template.iec`）が、`max_val` を返さないようにしました（doc は [min_val, max_val) です）。丸めで `max_val` になった値は引き直します（生成器を 2 回以上呼ぶことがあります。64 回続けて `max_val` になったときは `min_val` を返します）。また、`max_val - min_val` が LREAL の最大を超える範囲（-1e308〜1e308 など）で、無限大や NaN を `eno = true` で返していたのを、`min_val * (1 - u) + max_val * u` で計算して有限の値を返すようにしました。幅が LREAL に収まる範囲で、`max_val` にならない値は変わりません。
- `<接頭辞>_nextIntInRange`（`src/random/int_in_range_template.iec`）で、幅の広い範囲の偏りをなくしました。これまでは出力を幅で割った余りを使っていたので、幅が 2^31 を超えるあたりから、範囲の下の方の値が出やすくなっていました（-1500000000〜1499999999 で、負の値が約 65%）。2^32 - (2^32 mod 幅) 以上の出力を引き直します（棄却法。生成器を 2 回以上呼ぶことがあります。64 回続けて棄却されたときは最後の出力を使います）。棄却されなかった出力の結果は変わりません。全範囲（-2147483648〜2147483647）は、これまでどおり 1 回です。
- `<接頭辞>_nextPoisson`（`src/random/poisson_template.iec`）で、`lambda` が NaN のときをエラーにしました。これまでは範囲の検査を通り、IEEE 754 のとおりに比べるターゲットでは Knuth 法のループが終わりませんでした（jier では 737 などを `eno = true` で返していました）。
- `<接頭辞>_nextExponential`（`src/random/exponential_template.iec`）で `lambda` が NaN のとき、`<接頭辞>_nextGaussian`（`src/random/gaussian_template.iec`）で `sigma` または `mean` が NaN のときを、エラーにしました。これまでは NaN を `eno = true` で返していました。
- `jiec_quote`（`src/sys.iec`）は、復帰・改行・タブ・改ページ以外の制御文字（コード 1〜31 と 127）を、`$` と 2 桁の 16 進数で書くようにしました（エスケープ文字は `$1B`）。これまでは、その文字をそのまま入れていたので、結果が ST のリテラルとして正しくありませんでした。切るときは、これまでどおり閉じの `'` の後ろに `...` を付け、エスケープの途中では切りません。コード 0 の文字は、これまでどおりそのまま入れます。JiecUnit の `sys/sys.iec` の `jiec_quote` と同じ変更です。
- `Stats_standard_error_regression`（`src/stats/descriptive/standard_error.iec`）で、x の要素がすべて等しい（定数の）ときを、平方和によらずエラーにしました。`Stats_linear_regression` と同じ判定です。これまでは平方和がちょうど 0 のときだけをエラーにしていたので、平均が丸められる定数（0.1, 0.1, 0.1 など）では、傾きの標準誤差 約 5.9e16 を `eno = true` で返していました。
- `Stats_chi_square_gof`（`src/stats/inference/tests/chi_square_tests.iec`）で、期待度数が 0 以下か NaN の階級があるときをエラーにしました。これまでは、その階級を黙って飛ばしていたので、期待度数 0 の階級に観測があっても、残りの階級だけの統計量を `eno = true` で返していました（observed = [5, 5, 5]、expected = [0, 5, 10] で 2.5）。
- `sampleSize`（`src/stats/stats.iec`）で、正規の配列（下限 0）でないときをエラーにしました。doc のとおりです。これまでは要素数を `eno = true` で返していました。
- `Matrix_solve_iterative`（`src/linalg/solve/iterative.iec`）で、反復が発散して x の要素が無限大か NaN になったときをエラーにしました。これまでは、変化量が NaN になると収束の判定を通り、無限大や NaN の x を `eno = true` で返していました（[[1, 3], [3, 1]] など、対角優位でない行列）。
- `Vector_equal`（`src/vector/arithmetic.iec`）・`Vector_utils_is_zero`（`src/vector/utils.iec`）で、NaN の要素があるときをエラーにしました（`eno = false`、戻り値は `false`）。どこに NaN があっても同じ結果になるよう、先にすべての要素を確かめます。これまでは `abs(差) > 許容値` が NaN で偽になるため、NaN を含むベクトルを一致・零ベクトルと判定していました（jier では `abs(NaN)` が 0 を返すことも同じ結果になっていました）。同じ要素どうし（無限大どうしを含む）は、これまでどおり一致です。
- `Array_bubblesort_n_<型>`・`Array_mergesort_n_<型>`・`Array_quicksort_n_<型>`（`src/array/sort_template.iec`）で、`n` が -1 より小さいときをエラーにし、配列を変えないようにしました。`Array_copy_x_<型>`・`Stats_quantile` などと同じ扱いです。これまでは、負の `n` をすべて -1（配列全体）として並べ替えていました。
- `<接頭辞>_nextBernoulli`（`src/random/bernoulli_template.iec`）で、`prob` が 0.0〜1.0 の外か NaN のときをエラーにし、生成器の状態を変えないようにしました。`<接頭辞>_nextExponential` などと同じ扱いです。これまでは、`prob` = 2.0 で常に true、NaN で常に false を `eno = true` で返していました。
- `Stack_push`・`Stack_pop`・`Stack_peek`（`src/container/stack/stack_template.iec`）で、満杯への追加と空からの取り出し・参照を、`false` を返すだけにし、`eno` を変えないようにしました。`ArrayList_append`・`Dequeue_pop`・`LinkedList_pop`・`RingBuffer_enqueue` など、ほかのコンテナと同じ扱いです（満杯・空・見つからないは `false`、`eno = false` は内部の不整合と出力配列の不足）。これまでは `eno` も `false` にしていました。
- `hexencode`（`src/encoding/hex.iec`）・`base64encode`（`src/encoding/base64.iec`）・`base64url_encode`（`src/encoding/base64url.iec`）の `offset`・`length` の扱いを、`rle_encode` と同じにそろえました。`offset` は 0 から要素数まで（末尾ちょうどを含む）、`length` は -1 以上で、空の範囲（`length = 0`、または `length = -1` で `offset` が末尾）は空文字列を返し、`eno` は `true` のままです。これまで `hexencode` は `length = 0` をエラーにし、3 関数とも末尾ちょうどの `offset` をエラーにし、`base64encode`・`base64url_encode` は `length = 0` のとき `offset` を確かめていませんでした（範囲外の `offset` でも空文字列）。
- `Stats_standard_error_difference_of_means`・`Stats_standard_error_difference`（`src/stats/descriptive/standard_error.iec`）・`Stats_moving_average`（`src/stats/descriptive/arithmetic_mean.iec`）で、要素数の引数（`n_x`・`n_y`・`sample_size`・`n`）の 0 をエラーにしました。`Stats_mean` など、ほかの stats の関数と同じです（負の値は、これまでどおり全要素）。これまでは 0 を全要素として扱っていました。
- `standardError`（`src/stats/stats.iec`）を、標本標準偏差（ddof = 1）÷ √n にしました。一般的な平均の標準誤差（Excel の `STDEV.S / SQRT(n)`、SciPy の `sem`）と、`Stats_standard_error_mean` の既定と同じです。これまでは母標準偏差（ddof = 0）÷ √n でした（例: `[2, 4, 4, 4, 5, 5, 7, 9]` で 0.7071… → 0.7559…）。
- `Stats_chi_square_independence`（`src/stats/inference/tests/chi_square_tests.iec`）で、期待度数が正でないセル（合計が 0 の行・列）があればエラーにしました。SciPy の `chi2_contingency` と同じです。これまではそのセルを飛ばして統計量を計算し、自由度にはそのセルの行・列を数えていました。
- `Stats_wilcoxon_signed_rank`（`src/stats/inference/tests/nonparametric_tests.iec`）で、除く差を、絶対値が 1e-15 以下のものから、ちょうど 0 のものに変えました。SciPy（`zero_method='wilcox'`）と同じです。これまでは、単位の小さいデータ（例: 1e-16 の桁）の差がすべて 0 とみなされ、エラーになっていました。
- `String_split`（`src/string_lib/string_lib.iec`）で、分けた個数が `outputs` の要素数を超えるとき `eno` を `false` にしました。`outputs` には先頭からの分が入り、戻り値は `outputs` の要素数です（これまでと同じ）。これまでは残りを黙って捨てていました（例: `String_split('a,b,c,d,e', ',', outputs[4])` は 4 を返して `eno = true`）。
- `CRC32_bytes`（`src/hash/crc32.iec`）が、`dat` を `work` に写してから計算するのをやめ、`dat` を直接読むようにしました。`work` は引数に残しています（既存の呼び出しはそのままコンパイルできます）が、使いません。どの大きさの配列を渡してもかまいません（`array[0..0] of byte` や `dat` 自身でもよい）。これまでは、`work` が入力より短いとエラーにしていましたが、CRC を返すようになりました。jier では、1000 バイトの 1 回の計算が約 0.9 秒から約 0.55 秒になりました。`CRC32_string` は、文字列をバイトに展開するのに `work` を使うので、これまでどおり `len(txt)` 以上の要素が要ります。
- `Vector_is_parallel`・`Vector_is_orthogonal`（`src/vector/dot.iec`）の `tolerance` を、外積の大きさ・内積の絶対値と比べる値から、なす角の正弦（`||a × b|| / (||a|| ||b||)`）・余弦の絶対値と比べる値にしました。これまでは結果がベクトルの長さで変わり、小さい直交ベクトル（`[1e-10, 0, 0]` と `[0, 1e-10, 0]`、tolerance 1e-10）を平行と判定し、45° の小さいベクトル（`[1e-10, 0, 0]` と `[1e-10, 1e-10, 0]`）を直交と判定していました。また、約 0.005 rad の `[100, 0, 0]` と `[100, 0.5, 0]` を、tolerance 0.01 で平行でないとしていました。最大の成分で割ってから計算するので、大きいベクトル（`[1e200, 1e200, 0]` と `[2e200, 2e200, 0]` など）で途中の値があふれることもなくなりました。単位ベクトルどうしの結果は変わりません。零ベクトルは、これまでどおり、すべてのベクトルと平行かつ直交です（tolerance が正のとき）。NaN を含むときはエラーにします（これまでは環境によって異なり、jier では true でした）。無限大の扱いは、次の項目を見てください。
- `Matrix_rank`（`src/linalg/matrix/properties.iec`）の `tolerance` を、ピボットの絶対値と比べる値から、要素の絶対値の最大に対する比にし、既定値を 1e-10 から -1 にしました。負の値のときは max(m, n) × 2.22e-16 を使います（正方行列では `Matrix_inverse`・`Matrix_determinant` と同じ判定です）。0 のときは、ちょうど 0 のピボットだけを 0 とみなします。これまでは、`diag(1e-12, 1e-12)` の階数を 0、丸め誤差の範囲で特異な `[[1e10, 1e10], [1e10, 1.0000000000000002e10]]` の階数を 2 としていました。tolerance を指定している呼び出しは、その値を要素の最大の絶対値で割った値に直してください。a の NaN・無限大と、NaN の tolerance はエラーにしました。
- `Vector_normalize_l2`（`src/vector/norms.iec`）で、エラーにするのを、L2 ノルムが 1e-15 未満のときから、零ベクトル（すべての要素がちょうど 0）のときだけにしました。これまでは、`[1e-16, 0]`・`[3e-170, 4e-170]` などをエラーにしていました。NaN・無限大の扱いは変えていません。
- 3 次元ベクトルの向きだけで決まる関数（`src/vector/dot.iec` の `Vector_angle_from_cross_product`・`Vector_is_parallel`・`Vector_is_orthogonal`・`Vector_cross_product_unit`）で、NaN の成分をエラー、無限大の成分をエラーにしない扱いにそろえました。無限大は、最大の成分で割ったときの極限の向き（+∞ は 1、−∞ は −1、有限の成分は 0）として扱います。例: `[inf, 5, 0]` は `[1, 0, 0]` の向きです。これまでは、`Vector_angle_from_cross_product` は無限大をエラーにし、`Vector_is_parallel`・`Vector_is_orthogonal` は NaN・無限大で `false`（`eno = true`）を返し、`Vector_cross_product_unit` は NaN・無限大で NaN を返していました（jier では NaN で 0 除算で止まりました）。`Vector_cross_product_magnitude` は、NaN をエラーにし、無限大の成分があるときは、向きが平行でなければ無限大を返し、平行（または相手が零ベクトル）なら ∞ × 0 なのでエラーにします（これまでは NaN を `eno = true` で返すことがありました）。`Vector_is_unit`（`src/vector/norms.iec`）も NaN の要素をエラーにしました。向きの計算は private の関数 `private_vector3_direction` にまとめました。

### 修正 / Fixed

- `Stats_skewness`（`src/stats/descriptive/skewness.iec`）の `bias = false` で、補正の係数 sqrt(n(n-1)) / (n-2) を LREAL で計算するようにしました。これまでは n(n-1) を DINT で計算していたので、n が 46342 以上であふれ、jier では 0 を `eno = true` で返していました（PLC では負の値の平方根になります）。`skewness`（`src/stats/stats.iec`）も同じです。
- `Stats_trimmed_mean`・`Stats_winsorized_mean`（`src/stats/descriptive/mean.iec`）で、`proportion` が NaN のときをエラーにしました。これまでは、範囲（0 以上 0.5 未満）の検査を通って `lreal_to_dint` に NaN を渡していました（結果はターゲットによります。`Stats_winsorized_mean` では配列の範囲の外を読むことがあります）。8.0.0 の `Stats_quantile` の `p` と同じ直し方です。
- `Stats_wilcoxon_signed_rank`・`Stats_mann_whitney_u`（`src/stats/inference/tests/nonparametric_tests.iec`）で、統計量の平均と分散を LREAL で計算するようにしました。これまでは DINT の積で計算していたので、0 でない差が 1024 個以上（Wilcoxon）、n_x × n_y × (n_x + n_y + 1) が 2^31 - 1 を超えるとき（Mann-Whitney。n_x = n_y = 1024 など）にあふれ、分散が負になって z を 0 とし、p = 1 を `eno = true` で返していました（あふれた値が正のときは、誤った p 値でした）。分散が正でない・NaN のときは、z を 0 にせずエラーにします（2 個以上のデータでは起きません）。
- `Stats_p_value_normal_two_tailed`・`Stats_p_value_t_two_tailed`（`src/stats/inference/tests/test_core.iec`）を、2 × (1 − CDF(|x|)) ではなく、下側の確率から 2 × CDF(−|x|) で計算するようにしました。小さい p 値が相対精度を保ちます（z = 10 で 1.5239706048321e-23。これまでは 0。t = 100、df = 10 で 2.4496895554198e-16。これまでは 2.220446049250313e-16）。8.0.0 の `Stats_p_value_chi_square_right` と同じ修正です。t 検定・Mann-Whitney・Wilcoxon の小さい p 値も変わります。
- `Stats_t_test_ind`（`src/stats/inference/tests/t_tests.iec`）の Welch（`equal_var = false`）で、両方の群の分散がちょうど 0 のとき（`x = [0.25, 0.25, 0.25]`、`y = [0, 0, 0]` など）、自由度の式で 0 で割っていたのを直しました（jier は DIVISION_BY_ZERO で止まっていました）。自由度は、標準誤差と定数のデータの検査の後で計算し、この入力はエラー（`eno = false`）になります。
- `Vector_norm_l2`・`Vector_distance_l2`・`Vector_is_unit`（`src/vector/norms.iec`）と `Matrix_norm_frobenius`（`src/linalg/matrix/properties.iec`）で、最大の要素（距離では差）の絶対値で割ってから 2 乗の和を計算するようにしました。これまでは、2 乗の和が約 1.34e154 を超える要素で桁あふれし、無限大を `eno = true` で返し（`Vector_norm_l2([1e200, 1e200])`）、約 1.5e-162 未満の要素では下位桁あふれして 0 を返していました（`Vector_norm_l2([1e-200])`）。`Math_hypot`・`Matrix_norm_spectral` と同じ方法です。普通の入力でも、結果の最後の桁が変わることがあります。
- `Vector_normalize_l2`（`src/vector/norms.iec`）で、ノルムを上と同じ方法で計算するようにしました。これまでは、大きいベクトル（`[1e200, 1e200]`）でノルムが無限大になり、零ベクトル `[0, 0]` を `eno = true` で返していました。ノルムが LREAL の最大値を超えるベクトル（`[1e308, 1e308]`）も正規化します。ノルムが 1e-15 未満のときにエラーにするのは、これまでどおりです（8.0.0 に記載のしきい値）。
- `Vector_cross_product_magnitude`（`src/vector/dot.iec`）で、成分の指数を積と分けて扱い（成分を 2 の 600 乗の段で分けます）、外積を最大の成分の絶対値で割ってから大きさを計算するようにしました。これまでは、大きいベクトルで無限大（`[1e154, 0, 0]` と `[0, 1e154, 0]` で、正しくは 1e308）、小さいベクトルで 0（`[1e-100, 0, 0]` と `[0, 1e-100, 0]` で、正しくは 1e-200）を返していました。大きさの大きく違う成分が混ざっても正しい値を返します（`[1e200, 1e-200, 0]` と `[1e200, 0, 0]` で 1）。
- `Vector_cross_product`・`Vector_vector_triple_product`（`src/vector/dot.iec`）で、result に入力と同じ配列を渡したときに正しい結果を返すようにしました。すべての成分を計算してから result に書きます。これまでは、`Vector_cross_product(a:=v, b:=w, result:=v)` で、書いた result[0] を次の成分の計算に使っていました。
- `String_repeat`・`String_padStart`・`String_padEnd`（`src/string_lib/string_lib.iec`）で、結果が文字列の最大の長さを超えるとき、jier が `InterpreterFault: string length 1026 exceeds the declared type STRING[1024]` で止まっていたのを直しました（`String_repeat('ab', 600)`、`String_padStart('x', 3000)` など）。`String_repeat` のループは、結果が上限に届いたところで終わるようにしました。これまでは、PLC で `count`（`String_padStart`・`String_padEnd` では `targetLength` から求めた回数）の数だけ `concat` を呼んだので、2147483647 に近い値で 1 回のスキャンに約 21 億回のループになりました。空の `self` では、ループしません。
- `String_padStart`・`String_padEnd` で、`targetLength` が 2147483647 に近いとき、繰り返しの回数（`pad_len + len(padString) - 1`）が DINT であふれて負になり、空の文字列を返していたのを直しました（`String_padStart('', 2147483647, 'ab')` は、これからは `abab...` を `STRING_MAX_SIZE` - 1 文字に切ったものです）。
- `String_substitute`・`String_remove`（`src/string_lib/string_lib.iec`）で、置き換える・取り除く文字列が先頭にあるとき・末尾まで続くときに、長さ 0 の `mid` を呼ばないようにしました（`String_split` と同じ書き方です）。KEYENCE は `mid(x, 0, p)` をエラーにします（KV Studio では確かめていません）。jier での結果は変わりません。
- `HashSet_add`・`OrderedSet_add`・`LinkedHashSet_add`（`src/container/hashset/`・`orderedset/`・`linkedhashset/`）で、集合がいっぱいで追加に失敗したとき、`added` を false にしました。これまでは、戻り値は false なのに `added` が true でした（doc では、`added` は新しく追加したときだけ true です）。
- `base64decode`（`src/encoding/base64.iec`）・`base64url_decode`（`src/encoding/base64url.iec`）の書き込み位置の検査を、`i0 + offset` を作らない形にしました（`hexdecode` と同じく、`dat` の `offset` から後ろの要素の数 `i1 - i0 + 1 - offset` と、書いたバイト数を比べます）。これまでは、DINT の最大に近い `offset`（`2147483647` など）で和があふれて負になり、検査を通って配列の範囲の外に書いていました（jier は実行を止めます）。空のテキストは、これまでどおり `offset` によらず 0 を返します。
- `MersenneTwister_next`（`src/random/mersenne_twister.iec`）の状態を作り直す 2 つ目のループを、1 つ目のループの後の制御変数の値（IEC 61131-3 では処理系によります）からではなく、`N - M`（227）から始めるようにしました。jier では、結果は変わりません。
- `huffman_encode`（`src/compress/huffman.iec`）で、符号を DWORD の上位に寄せるのを、1 ビットずつ最大 31 回のシフトから、1 回のシフトにしました。結果は変わりません。`huffman_decode` から、使っていない変数と、同じ値を 2 回計算していたループを消しました。
- `ArrayList_copy`（`src/container/arraylist/arraylist_template.iec`）で、初期化していない `dest` にもコピーできるようにしました。`Stack_copy`・`Dequeue_copy` と同じです。これまでは `dest` の capacity（初期化していなければ 0）と要素数を比べていたので、`false` を返して何もコピーしませんでした。`dest` は `self` と同じ型なので、大きさはいつも足ります。代わりに、`self` の要素数が 0〜容量の外のときに `false` を返します。
- `HashMap_equals`・`HashMap_hash`（`src/container/hashmap/hashmap_template.iec`）で、容量分のキーの一時配列を作ってからキーごとに探す（`equals` は最大 3 回、`hash` は 1 回）のをやめ、エントリを直接たどるようにしました。`equals` は相手の表を 1 回だけ探し、`hash` はエントリに保存したキーのハッシュ値を使います。結果は変わりません。`HashSet_equals`（`src/container/hashset/hashset_template.iec`）は、裏の HashMap の `equals` を使うようにしました（容量分の一時配列がなくなります）。

### その他 / Other

- doc と README に、次の 2 つの注意を書きました。コードは変えていません。
  - `LCG_nextIntInRange` は、幅が偶数のとき結果の規則性が強いこと（幅 2 では 2 つの値が交互に出る）。
  - `String_hash` は ASCII 以外の文字を含むキーに 0 を返すので、そのキーを入れたハッシュマップなどの探索が線形になること。
- `src/` と `test/` のコメントと doc プラグマに残っていた日本語を、すべて英語にしました（`src/stats/`・`src/vector/`・`src/hash/`・`src/linalg/`・`src/string_lib/`・`src/encoding/`・`src/math/` と、`test/stats/`・`test/math/` の 67 ファイル）。コードは変えていません。コンパイルした XML の `Documentation`（開発環境で読む説明）が英語になります。テストのデータとして日本語を使う文字列は、そのままです。lint の `doc-language` の基準値は 985 件から 160 件になりました。残りは日本語でない記号（`≈`・`→`・`λ` など）です。
- doc を直しました。コードは変えていません。
  - `Stats_kahan_sum`（`src/stats/sequences/accumulate.iec`）は、Kahan/Neumaier ではなく、ふつうの Kahan の補正です（1e100、1.0、-1e100 を足すと 0 になり、1 にはなりません）。
  - `src/stats/stats.iec` の `skewness`・`kurtosis` の見出しを、コードとテストに合わせました（歪度はバイアスを補正した G1、尖度はバイアスを補正した超過尖度 G2 です）。`standardError` は ddof = 1 に変えました（互換性に影響する変更を参照）。`coefficientOfVariation` の見出しは「標準偏差 / |平均|」にしました。
  - `Stats_covariance_matrix` の結果の大きさ（n × n ではなく、データの列数 × 列数）、`Stats_coefficient_of_variation` の式（std / |mean|）、`Stats_mean_axis` の `axis`（1 は 1 番目の添字を縮めて列ごとの平均、2 は 2 番目の添字を縮めて行ごとの平均）、`Stats_welford_finalize` の `m2`（偏差の 2 乗の和）、`Stats_mean_acc` の `n`（足した値の個数）、`Stats_rankdata` の `rank_type`（同じ値の順位の付け方）、`Stats_quantile` の `p`（[0, 1] の確率）の説明を直しました。
  - `Stats_test_pearson_correlation`・`Stats_linear_regression`・`Stats_trimmed_mean`・`Stats_winsorized_mean`・`Stats_relative_stddev` の `@error` に、エラーになる条件を書きました。
  - `Matrix_rank`（`src/linalg/matrix/properties.iec`）の doc に、a を書き換えること（「It is overwritten.」）を書きました。ほかの、a をその場で書き換える関数と同じ書き方です。
  - `Matrix_scaling_2d`・`Matrix_scaling_3d`（`src/linalg/transform/scaling.iec`）の doc で、scaling の大きさを 2x2・3x3 から、コードのとおり 3x3・4x4 の同次座標の行列に直しました。
  - `Matrix_multiply`・`Matrix_transpose`（`src/linalg/matrix/arithmetic.iec`）の doc に、result に a や b と同じ配列を渡してはいけないことを書きました。
  - `src/vector/dot.iec` の doc から、起こらないエラー「入力配列の大きさが 3 でないとき」を消しました。引数は `array[0..2]` に固定されているためです。
  - `String_fromAsciiCharCode1`（`src/string_lib/string_lib.iec`）の doc を、コードに合わせました。これまでは「入力を 0〜127 に正規化する」とありましたが、範囲外はエラーです。
  - `Array_index_of_<型>`・`Array_last_index_of_<型>`（`src/array/search_template.iec`）の doc に、下限が負の配列では、戻り値の -1 が「添字 -1 で見つかった」と「見つからない」を区別できないこと（`Array_contains_<型>` で区別できること）を書きました。
  - `LinkedList_copy`・`LinkedHashMap_copy`（`src/container/linkedlist/`・`linkedhashmap/`）の doc に、`self` と `dest` に同じ変数を渡せないこと（`dest` を先に空にするので、自分自身へのコピーは中身を消します）を書きました。
  - `Dequeue_append`・`Dequeue_appendleft`・`Dequeue_pop`・`Dequeue_popleft`・`Dequeue_first`・`Dequeue_last`・`Dequeue_contains`（`src/container/dequeue/dequeue_template.iec`）の doc から、「エラーのとき ENO を false にする」を消し、ENO は変えず、満杯・空は戻り値で分かると書きました。コードは ENO を変えていませんでした。
  - `percentdecode`（`src/encoding/percent.iec`）の doc に、0x7F より大きいバイト（`%C3%A9` などの UTF-8）がエラーになることを書きました。動作は変わりません。
  - `jiec_wildcard_match`（`src/sys.iec`）の doc から、JiecUnit と入力の名前が違うという説明を消しました。JiecUnit の `develop` で、入力の名前を JiecLib と同じ `text_str` にしたためです。
- テストを 1 つにまとめるファイル（`test/array/test_array.iec`・`test/compress/test_compress.iec`・`test/container/test_container.iec`・`test/hash/test_hash.iec`・`test/linalg/test_linalg.iec`・`test/random/test_random.iec`・`test/stats/test_stats.iec`・`test/vector/test_vector.iec`）のテストの一覧に、個別のテストファイルに後から足した 38 のテストを加えました。まとめるファイルを PLC で実行したときに、これらのテストが実行されていませんでした（jier と CI は個別のファイルを実行するので、影響はありませんでした）。
- `Math_atan2`（`src/math/atan2.iec`）の doc の引数のタグ `@in` を、ほかと同じ `@input` にしました。`Stats_quantile` の doc で重複していた「0 is an error.」を消しました。
- `test/stats/test_stats_basic.iec` の先頭のコメントから、「jier では実行しない」という古い説明を消しました（jier で実行しています）。
- テストの JiecUnit を v9.0.0（release commit bc1d404）にしました。
- jiepp 1.8.0 を同梱する Jiecc 9.14.0（Windows）で、`scripts/run_tests.py` のすべての検査が通ることを確かめました（JiecUnit v8.4.0 と v9.0.0 のどちらでも）。
- README.md の JiecUnit のサブモジュールの更新の手順を、固定したコミットに合わせる `git submodule update --init --recursive` にしました。これまでの `git submodule update --remote` は、確認していない JiecUnit の最新に進めます。固定する版を新しくするときの手順として残しました。
- `.gitignore` に、`scripts/package_release.py` の使い方の例が出力先にしている `dist/` を加えました。
- `OrderedMap_delete`（`src/container/orderedmap/orderedmap_template.iec`）の doc に、削除の時間がキーの数に比例することと、同じ挿入順を保ち一定時間で削除する LinkedHashMap（`LinkedHashMapAccessOrder` なし）を書きました。
- CI（`.github/workflows/ci.yml`・`pr-checks.yml`）に `concurrency` を設定しました。Pull Request に新しい commit を push すると、その Pull Request の前の commit の実行を取り消します。`main` への push の実行は取り消しません。
- PR テンプレート（`.github/pull_request_template.md`）の「確認したこと」に、コンパイルした XML の検査（`lint.py --xml-dir`・`pou_inventory.py --check`）、まとめるテストファイルへの登録、`target_table.py --update`、`test_run_tests.py` を足しました。AGENTS.md と CI が求める検査のうち、テンプレートに無かったものです。
- `OrderedMap_copy`（`src/container/orderedmap/orderedmap_template.iec`）で、挿入順のキーを、容量の分ではなく使っている分だけ写すようにしました。結果は変わりません（`OrderedSet_copy` も同じです）。
- `Matrix_vector_multiply`（`src/linalg/matrix/arithmetic.iec`）の doc に、result に v と同じ配列を渡してはいけないこと（結果が誤る）を書きました。`Matrix_multiply`・`Matrix_transpose` と同じです。成分が 3 つの `Vector_cross_product` は一時変数で別名に対応しましたが、大きさが任意のベクトルでは作業配列が要るためです。
- `src/hash/` の private 関数のうち、中身が同じで名前だけ違うものを、`src/hash/hash_private.iec` の `private_hash_hexbyte`・`private_hash_hexword_be`・`private_hash_number`・`private_hash_leftrotate`・`private_hash_range` にまとめました（これまでは CRC32・MD5・SHA-1・SHA-256・SHA-512 の 2〜5 か所に同じものがあり、範囲の検査は `private_CRC16_range` と 5 つの関数の中に書いてありました）。どのハッシュの XML も、この 5 つの関数を持ちます。複数のハッシュの XML を取り込むと同じ POU が重なりますが、中身は同じなので、飛ばしても上書きしてもかまいません。結果は変わりません。
- `Vector_norm_l2`・`Vector_normalize_l2`・`Vector_is_unit` の、最大の要素で割ってから 2 乗和をとる計算を、private の関数 `private_vector_norm_l2_scaled` にまとめました。結果は変わりません。
- `Matrix_eigenvalue_compute`・`Matrix_norm_spectral`・`Matrix_solve_least_squares` の Jacobi 法を、private の関数 `private_linalg_jacobi_eigen`（`src/linalg/eigenvalue/jacobi.iec`）にまとめました。結果は変わりません。
- `Stats_rankdata`（`src/stats/sequences/rank.iec`）と `Stats_mode`（`src/stats/descriptive/mode.iec`）の並べ替えを、挿入ソート（O(n²)）からクイックソート（平均 O(n log n)）に変えました。結果と引数は変わりません。jier で n = 1000 の 1 回が、`Stats_rankdata` は約 27 秒から約 1.2 秒、`Stats_mode` は約 17 秒から約 1.0 秒になりました。`Stats_rankdata` を使う `Stats_spearman`・`Stats_mann_whitney_u`・`Stats_wilcoxon_signed_rank` も速くなります。
- JSON の文字列を書くとき（`Json_addString` など）のエスケープ（`src/json/json_private.iec` の `private_json_escape`）で、エスケープの要らない連続した文字をまとめて連結するようにし、長い文字列で速くしました（jier で 1000 文字が約 0.48 秒から約 0.31 秒）。出力は変わりません。

## [8.0.0] - 2026-12-06

### 互換性に影響する変更 / Breaking changes

- `Stats_lgamma`（`src/stats/distributions/core/special_functions.iec`）で、x が 2.5599e305 より大きいときをエラー（`eno = false`、結果 0）にしました。ln Γ(x) が約 2.55998e305 から LREAL に収まらないためです。これまでは、doc に「すべての正の LREAL で有限」とありましたが、無限大を `eno = true` で返していました。x が 1e300 を超えるときは、途中の値があふれない式で計算するので、2.5599e305 までは有限の値を返します（1e300 以下の結果は変わりません）。
- `Stats_quantile`・`Stats_quantiles`（`src/stats/sequences/quantile.iec`）、`Stats_rankdata`（`src/stats/sequences/rank.iec`）、`Stats_select_kth`（`src/stats/sequences/sort_select.iec`）で、`n` が -1 より小さいときをエラーにしました。これまでは、-1 と同じく全要素を使っていました（doc では、全要素は -1 だけでした）。`src/stats/descriptive/` の関数（`Stats_mean` など）の `n` は変えていません。
- `src/linalg/` の `Matrix_inverse`・`Matrix_solve_gaussian`・`Matrix_lu_decompose`・`Matrix_cholesky_decompose`・`Matrix_qr_decompose`・`Matrix_determinant`・`Matrix_solve_iterative` で、特異（0 に近いピボット・対角要素・列のノルム）の判定を、絶対値の 1e-15 から、行列の要素の絶対値の最大（QR は、その列のもとのノルム）の n × 2.22e-16 倍（丸め誤差の大きさ）にしました。これまでは、要素の小さい正則な行列（`diag(2e-16, 4e-16)` など）を特異としてエラー（行列式は 0）にし、要素の大きい、丸め誤差の範囲で特異な行列（`[[1e10, 1e10], [1e10, 1.0000000000000002e10]]` など）を、エラーにせず誤差だらけの結果を返していました。要素の大きさの比が約 1e15 を超える行列（`diag(1e10, 1e-10)` など）も、新たに特異になります。
- `Matrix_eigenvector_compute`（`src/linalg/eigenvalue/eigenvector.iec`）で、0 とみなすピボットを、絶対値の 1e-12 以下から、a − λI の要素の絶対値の最大の 1e-10 倍以下にしました。これまでは、要素の小さい行列で誤った固有ベクトルを `eno = true` で返し（`diag(2e-13, 1e-13)` と λ = 2e-13 で 2 番目の単位ベクトル）、要素の大きい行列では、`Matrix_eigenvalue_compute` で求めた固有値をエラーにしていました（要素が 1e6 程度の 4 × 4 の行列で、4 つのうち 2 つ）。
- `rle_encode`（`src/compress/rle.iec`）で、`length` が -1 より小さいとき、`offset` が `dat` の末尾より後ろのとき（`length` が既定の -1 や 0 のときも）をエラーにしました。これまでは、エラーにせず 0 を返していました（doc では範囲外はエラーでした）。`offset` が `dat` の末尾ちょうどで `length` が -1 のときは、空の入力として 0 を返します。
- `Matrix_solve_least_squares`（`src/linalg/solve/least_squares.iec`）を、正規行列 aᵀa を Jacobi 法で対角化して解を組み立てる方法（最小ノルム解 pinv(a) b）に作り直しました。これまでは、階数の判定が絶対値の 1e-15 で、階数が落ちたときは対角に 1e-7 を足して解いていたので、要素の小さい行列で誤った解を `eno = true` で返していました（a = [[1e-8], [2e-8]]、b = [1e-8, 2e-8] で、解 1 に対して約 5e-9）。aᵀa の固有値が最大の 10 × (m + n) × 2.22e-16 倍以下の方向は 0 とみなします（小さい行列では、特異値が最大の約 1e-7 倍以下）。a・b の NaN・無限大と、解のあふれをエラーにし、「法方程式が不整合」のエラーはなくしました（起きないためです）。列より行の少ない a も、最小ノルム解を返します。
- `jiec_quote`（`src/sys.iec`）は、復帰（CR）・改行（LF）・タブ・改ページを、ST のリテラルのエスケープ（`$R`・`$L`・`$T`・`$P`）で書くようにしました。これまでは、その文字をそのまま入れていたので、結果が ST のリテラルとして正しくありませんでした。
- `jiec_quote` は、クォートした結果が収まるとき（`STRING_MAX_SIZE` - 1 文字以下）、切らずに返すようにしました。これまでは、収まる文字列でも `...` の分の余白を常に取っていたので、上限に近い長さの文字列を切っていました。切るときは、これまでどおり閉じの `'` の後ろに `...` を付け、エスケープの途中では切りません。
- 必要な Jiecc を 9.4.0 以降から 9.6.0 以降にしました。`src/bytes/`・`src/convert/`（`src/json/` も使います）が使う `dint_to_lword` が、Jiecc 9.4.0 の jier（`jiecc --run`）にないためです。Jiecc 9.4.0 では、`src/sys.iec` の `{#error}` でコンパイルを止めます。

### 追加 / Added

- 文字列と数値の変換のライブラリ `src/convert/` を追加しました。10 進の整数・実数の文字列の変換（`Convert_stringToDint`・`Convert_stringToLint`・`Convert_stringToLreal`）、真偽値（`Convert_stringToBool`）、16 進（`Convert_hexToDword`・`Convert_hexToLword`）、文字列の途中から読む `Convert_scanDint`・`Convert_scanLint`・`Convert_scanLreal`、実数の文字列化（固定小数点の `Convert_lrealToFixed`、`%g` に近い `Convert_lrealToGeneral`）です。不正な文字列・範囲外の値は、どのターゲットでも `eno = false` にします。数字の間の `_` は、IEC 61131-3 のリテラルと同じ規則で許します。テスト（`test/convert/test_parse.iec`・`test/convert/test_format.iec`）は jier で実行できます。
- バイト列のライブラリ `src/bytes/` を追加しました。エンディアンの入れ替え（`Bytes_swapWord`・`Bytes_swapDword`・`Bytes_swapLword`）、バイト配列からの読み書き（`Bytes_get<型>`・`Bytes_put<型>`。WORD〜LWORD、INT〜ULINT、REAL・LREAL）、Modbus のレジスタの 4 つの語順（ABCD・CDAB・BADC・DCBA）での読み書き（`Bytes_getReg<型>`・`Bytes_putReg<型>`。DINT・UDINT・REAL・LINT・LREAL）です。REAL・LREAL のビット列は、`real_to_dword` などに頼らず演算で組み立てるので、ターゲットによらず同じ結果になります。テスト（`test/bytes/test_swap.iec`・`test/bytes/test_pack.iec`・`test/bytes/test_register.iec`・`test/bytes/test_ieee754.iec`）は jier で実行できます。
- JSON のライブラリ `src/json/` を追加しました。組み立て（`JsonWriter_t` と `Json_writerInit`・`Json_beginObject`・`Json_endObject`・`Json_beginArray`・`Json_endArray`・`Json_add<型>`・`Json_writerText`。途中の失敗は最後の `Json_writerText` の `eno` で分かります）と、パス（`a.b[2].c`）で値を 1 つ取り出す読み取り（`Json_exists`・`Json_get<型>`・`Json_isNull`・`Json_count`・`Json_getRaw`）、全体の検査（`Json_validate`）です。文字列の UTF-8 の文字はそのまま通します。テスト（`test/json/test_writer.iec`・`test/json/test_reader.iec`）は jier で実行できます。
- 日付と時刻のライブラリ `src/datetime/` を追加しました。年月日・時分秒との変換（`DateTime_make`・`DateTime_split`）、閏年・月の日数・曜日・年内の日（`DateTime_isLeapYear`・`DateTime_daysInMonth`・`DateTime_dayOfWeek`・`DateTime_dayOfYear`）、日・月の加算（`DateTime_addDays`・`DateTime_addMonths`）、UTC への変換（`DateTime_toUtc`）、Unix 時刻（`DateTime_toUnixSeconds`・`DateTime_fromUnixSeconds`・`DateTime_toUnixMillis`・`DateTime_fromUnixMillis`）、差（`DateTime_diffSeconds`）、ISO 8601 の文字列との変換（`DateTime_toIso8601`・`DateTime_fromIso8601`）です。範囲は 1970-01-01〜2399-12-31 で、範囲外はエラーにします。暦は整数だけで計算し、DT との変換だけをターゲットごとに分けています（OMRON は `DtToDateStruct`・`DateStructToDt`）。テスト（`test/datetime/test_calendar.iec`・`test/datetime/test_unix.iec`・`test/datetime/test_iso8601.iec`）は jier で実行できます。
- これらのライブラリは、jier でだけ確かめました。OMRON の実機・Sysmac Studio での確認はまだです。特に datetime の OMRON の分岐（`_sDT` の `Nsec` の型、`DtToDateStruct`・`DateStructToDt` の引数名）は、jier では通らないので確かめていません。
- `jiec_wildcard_match`（`src/sys.iec`）を追加しました。文字列がワイルドカードのパターン（`*` は 0 文字以上の任意の文字列、`?` は任意の 1 文字）に一致するかを返します。大文字と小文字は区別し、パターンは文字列の全体に一致する必要があります。JiecUnit 8.4.0 がテストの絞り込み（`JIECUNIT_FILTER`）に使うため、JiecUnit の `sys/sys.iec` と同じものです。

### 修正 / Fixed

- `rle_encode`・`rle_decode`・`huffman_encode`・`huffman_decode`（`src/compress/`）、`hexdecode`（`src/encoding/hex.iec`）、`bitset_extract`・`bitset_insert`（`src/bitset/bitset.iec`）の範囲の検査を、`i0 + offset + length` や `pos + width` を作らない形にしました（`offset > i1 - i0 + 1 - length` など。`src/bytes/` と同じ書き方です）。これまでは、DINT の最大に近い `offset`・`length`・`dst_offset`・`pos`・`width`（`2147483647` など）で和があふれて負になり、検査を通って配列の範囲の外を読み書きしていました（bitset の 2 つは、`width` が大きいと約 21 億回のループになりました）。
- `Stats_quantile`・`Stats_quantiles`（`src/stats/sequences/quantile.iec`）で、`p` が NaN のときをエラーにしました。これまでは、範囲（0〜1）の検査を通って、`lreal_to_dint` に NaN を渡していました（結果はターゲットによります）。
- `Array_copy_x_<型>`（`src/array/copy_template.iec`）で、`src` と `dst` に同じ配列を渡し、`dst_index` が `src_index` より後ろで範囲が重なるときに、後ろから写すようにしました（memmove と同じ結果）。これまでは前から写したので、写す前の値が上書きされていました（[1, 2, 3, 4, 5, 6] の 0 から 4 個を 2 へ写すと、[1, 2, 1, 2, 3, 4] ではなく [1, 2, 1, 2, 1, 2]）。
- `src/vector/dot.iec` の `Vector_angle_from_cross_product`、`src/linalg/` の `Matrix_eigenvalue_compute`・SVD・行列のノルム（`svd.iec`・`eigenvalue.iec`・`properties.iec`）で、NaN・無限大の判定の上限を `1.7e308` から LREAL の最大値（`1.7976931348623157e308`）にしました。これまでは、1.7e308 より大きい有限の値（入力と結果）もエラーにしていました。
- `src/random/int_in_range_template.iec` の `<接頭辞>_nextIntInRange` で、負の DINT を `dint_to_dword` に、最上位ビットの立った DWORD を `dword_to_dint` に渡すのをやめ、LINT の数値の演算で計算するようにしました。ビットをそのまま移さず、数値として変換するターゲットでも、範囲の中の値を返します。jier での結果は変わりません。
- `jiec_time_remainder`（`src/sys_conv.iec`）は、単位を 2 倍ずつ大きくする回数に DINT の範囲の上限を付けていたため、小さい単位でとても遅くなっていました（`jiec_time_remainder(T#1d, T#0.000001ms)` は jier で 150 秒以内に終わりませんでした）。上限を外しました。結果は変わりません。`jiec_time_quotient` は変わりません。
- `time_to_literal` は、TIME の最小値（-2^63 ns）の符号を反転する計算で TIME の範囲を超えていました。先に 1 日を取り出してから反転します。jier の TIME はあふれないので、jier ではこれまでも正しい結果でした（PLC では確かめていません）。
- `samples/fft_vibration`: 窓を掛ける前に信号の平均（直流）を引くようにしました。これまでは直流がビン 1 に漏れるため、オフセットが大きいと（例: 2.0）64 Hz のピークではなく 4 Hz を報告していました。`dc_amplitude` は平均から求めます。
- Jiecc 9.10.0 の jier（`jiecc --run`）で、`src/sys_conv.iec` を取り込むプログラムが実行できなかったのを直しました。Jiecc 9.10.0 の jier は `bool_to_string`・`uint_to_uint`・`udint_to_udint` を標準の関数として持ち、同じ名前の定義をエラー（DUPLICATE_SYMBOL）にします。Jiecc 9.10.0 以降の jier では、これらを定義しません（jier の `bool_to_string` も `'true'`・`'false'` を返します）。Jiecc 9.8.0 以前の jier の `bool_to_string` は `'TRUE'`・`'FALSE'` を返すので、これまでどおり定義します。PLC 向けのコードは変わりません。
- Jiecc 9.10.0 の jier は、宣言した長さより長い文字列を変数や入力に入れると、実行を止めます（9.8.0 以前は切っていました）。jier では、`jiec_concat` の結果を `STRING_MAX_SIZE` 文字に、コンソール（`Console_print`・`Console_puts`）の行を `CONSOLE_MAX_COLS` 文字に切ってから入れるようにしました。PLC 向けのコードは変わりません。

### その他 / Other

- テストの JiecUnit を v8.4.0（256bd36）にしました。Jiecc 9.10.0 の jier で、長い失敗のメッセージやコンソールの行を切ってから出すので、実行が止まりません。
- `SHA512_bytes`・`SHA512_string`（`src/hash/sha512.iec`）の計算を、64 ビットの値を DWORD 2 つに分けて小さな関数で回す形から、LWORD で回す形に書き直しました。1 ブロック（128 バイト）あたりの関数の呼び出しが約 3,400 回から 8 回になり、jier では 1 ブロックの計算が約 0.7 秒から約 0.1 秒になりました。足し算は、これまでと同じく上位・下位の 32 ビットを ULINT で別々に足すので、あふれた足し算の扱いにはよりません。ダイジェストは変わりません。
- `String_asciiCharCodeAt`（`src/string_lib/equivalence.iec`）で、文字を ASCII の表から `mid` で 1 つずつ（最大 127 回）比べて探すのをやめ、`find` 1 回で探すようにしました（見つけた文字をもう一度比べて確かめます）。jier では 1 文字あたり約 8 ms から約 0.25 ms になりました。結果は変わりません。この関数は、hash・encoding の文字列版の関数や `String_lower`・`String_upper` などが使います。
- `src/linalg/` の上の関数の doc を英語で書き直しました。崩れていた日本語（「設き、逆速を求める」「反複接触法」など）を直し、引数の配列を書き換えるかどうか（`Matrix_inverse`・`Matrix_solve_gaussian`・`Matrix_determinant`・`Matrix_eigenvector_compute` は `a` を書き換えます）と、0 とみなす判定の基準を書きました。
- README.md の構成を揃えました。ライブラリの節は、どれも説明・XML の生成コマンド・POU の表・補足の順にし、表の見出しを `POU`（ファイルごとに分けるライブラリは `ファイル`・`POU`・`説明`）にしました。ファイルごとに取り込むライブラリ（compress・encoding・hash・math・random）と container のテストの生成コマンドは、`<ファイル>`・`<コンテナ>` を置き換える 1 行にしました。取り込み方の節を、Releases の zip・Jiecc で XML を作る・テンプレートの 3 つに分け、zip を使うときは Jiecc が要らないことと、`sys` の説明を足しました。hash・random の節に、利用例（`samples/modbus_crc`・`samples/random_process_variation`）へのリンクを足しました。
- README.md に、載せていなかった POU を足しました（array の `_n` のソート、random の `init`・`initByArray`・`next`、stats の `cv.iec`・`mad.iec`・`standard_error.iec`・`sums.iec` などのファイルの POU）。stats の表は、ファイル名ではなく POU の名前を書きました。container の表の名前が、生成される POU の名前の末尾であることを書きました。hash の「すべての関数に文字列版とバイト配列版がある」という誤りを直しました（CRC-16・チェックサムはバイト配列だけです）。
- CONTRIBUTING.md の「ドキュメント」に、README.md のライブラリの節の書き方を足しました。samples の README.md と CONTRIBUTING.md の、句点の後の余分な空白を消しました。リリースの zip の `IMPORT_NOTES.txt`（`scripts/package_release.py`）が指す README.md の節の名前を、新しい見出しに合わせました。

## [7.0.0] - 2026-11-28

### 互換性に影響する変更 / Breaking changes

- `src/encoding/json_string.iec` の `json_escape`・`json_unescape` で、`\f` を改ページ（0x0C）に対応させました（RFC 8259）。これまでは垂直タブ（0x0B）に対応させていました。`json_escape` は、0x0C を `\f`、0x0B を `\u000B` にします。`json_unescape` は、`\f` を 0x0C にします。
- 統計ライブラリ（`src/stats/`）で、これまで値を返していた入力をエラー（`eno = false`）にしました。
  - 使う要素数 `n` が 0 のとき: `Stats_mean`・`Stats_mean_kahan`・`Stats_winsorized_mean`・`Stats_geometric_mean`・`Stats_harmonic_mean`・`Stats_mean_absolute_deviation`・`Stats_median_absolute_deviation`・`Stats_median`・`Stats_mode`・`Stats_coefficient_of_variation`・`Stats_moment`・`Stats_central_moment`・`Stats_quantile`。これまでは、ゼロ除算や配列の範囲外の参照になるか、意味のない値を `eno = true` で返していました。
  - 重みの和が 0 の `Stats_weighted_mean`、逆数の和が 0 の `Stats_harmonic_mean`、`n` が配列より大きい `Stats_rankdata`。
  - 正規でない配列（下限が 0 でない配列）: `Stats_wilcoxon_signed_rank`・`Stats_chi_square_independence`・`Stats_covariance_matrix`。これまでは受け付けていました。`Stats_t_test_paired`・`Stats_shapiro_wilk`・`Stats_sums_cumsum`・`Stats_mean_axis` は、範囲外の参照になっていたのをエラーにしました。
  - 定数の標本を渡した `Stats_test_pearson_correlation`（`Stats_pearson` のエラーを見ていませんでした）。
  - 定数の標本を渡した `Stats_spearman`、2 つの群がどちらも定数（プールした標準偏差が 0）の `Stats_cohens_d`・`Stats_hedges_g`。これまでは 0 を `eno = true` で返していました（`Stats_pearson` に合わせました）。
  - 正規でない配列を渡した `Stats_t_test_ind`。これまでは、誤った統計量を `eno = true` で返していました。`Stats_t_test_1samp`・`Stats_jarque_bera` は、内側の関数の失敗に頼らず、最初に検査します（結果は変わりません）。
  - 分布の関数が失敗したとき: 信頼区間（`Stats_ci_*`）、p 値（`Stats_p_value_*`）、t 検定、カイ二乗検定、Mann-Whitney、Wilcoxon、Jarque-Bera、Shapiro-Wilk、相関の検定。これまでは、失敗した値のまま結果を作っていました。
  - `src/stats/stats.iec` の関数（`sum`・`mean`・`variance`・`standardDeviation`・`sampleVariance`・`standardError`・`skewness`・`kurtosis`・`geometricMean`・`harmonicMean`・`coefficientOfVariation`・`median`）: 内側の `Stats_*` の関数が失敗したとき。これまでは、失敗を見ていなかったので、どの入力でも `eno = true` でした（正規でない配列、要素が足りない標本、0 以下の要素の幾何平均、平均が 0 の変動係数などで、0.0 を返していました）。
  - `Stats_median`: 作業用の配列（`work1`・`work2`）が正規でない、または使う要素数より短いとき。これまでは 0.0 を `eno = true` で返していました。
  - `Stats_chi_square_pdf`・`Stats_chi_square_cdf`: x > 0 で、自由度が 2^-1021（約 4.45e-308。自由度 / 2 が LREAL の正規化数でなくなる値）より小さいとき。`Stats_chi_square_pdf` は、密度が LREAL に収まらないときも（x が 0 にごく近く、自由度が 2 より小さいとき。これまでは jier で 0 を `eno = true` で返していました）。`Stats_chi_square_ppf`: p が 0・1 以外で、自由度が約 6.37e-16 より小さいとき。`Stats_student_t_pdf`・`Stats_student_t_cdf`・`Stats_student_t_ppf`: 自由度が約 6.37e-16 より小さいとき。`Stats_beta_incomplete`: a か b が約 3.18e-16 より小さいとき。これまでは、どれも `Stats_lgamma` の失敗を見ずに、誤った値を `eno = true` で返していました（`Stats_p_value_chi_square_right` も同じです）。
- `Stats_quantile`（`src/stats/sequences/quantile.iec`）の type 1〜4 を、Hyndman and Fan (1996) の定義（R の `quantile(type=)` と同じ番号）に合わせました。これまでは定義と違う値を返していました（[1, 2, 3] の p = 0.5 で、type 2 が 3、type 3 が 2.5。正しくはどちらも 2）。type 7 は変わりません。type 5・6 は、これまでどおり対応していません。要素が 1 つのときも、対応していない type はエラーにします。
- `Stats_rankdata`（`src/stats/sequences/rank.iec`）の `rank_type` 3（first）を、同じ値に出現順で別々の順位を付ける動作にしました（これまでは min と同じでした）。0〜3 以外の `rank_type` はエラーにします。
- t 検定（`Stats_t_test_1samp`・`Stats_t_test_ind`・`Stats_t_test_paired`）の `ci_lower`・`ci_upper` を、両側 95 % の信頼区間（t 分布の 97.5 % 点 × 標準誤差）にしました。これまでは、自由度によらず ±2.0 × 標準誤差でした。信頼水準は、新しい入力 `conf_level`（省略時 0.95）で変えられます。0 より大きく 1 より小さい値でなければ `eno = false` にします。引数を位置で渡している呼び出しは、`conf_level` を足さないとコンパイルできません（名前で渡している呼び出しは、そのままで 95 % です）。
- 分布と特殊関数（`src/stats/distributions/`）の精度を上げました。結果は 7 桁目以降が変わります（これまでの `Stats_erf` は誤差が約 1e-7、`Stats_gamma`・`Stats_lgamma` は係数が 2 つ欠けていました）。これに伴い、p 値なども同じ桁で変わります。
  - `Stats_erf`・`Stats_erfc` は、級数と連分数で計算します（`Stats_erfc` は 1 - erf ではなく直接計算します）。`Stats_normal_cdf` は `Stats_erfc` を使います。
  - `Stats_normal_ppf`・`Stats_chi_square_ppf`・`Stats_student_t_ppf` は、収束を確かめる反復に変えました。これまでは、裾で大きく外れていました（`Stats_normal_ppf(1e-6)` が -4.50。正しくは -4.753424）。
  - `Stats_gammainc`・`Stats_gammaincc`・不完全ベータ関数は、収束するまで反復し、上限（100000 回）で収束しなければ `eno = false` にします。これまでは、200 回（100 回）で黙って打ち切っていました（`Stats_chi_square_cdf(10000, 10000)` が 0.49947。正しくは 0.501881）。a が 1e-3 より小さいときは、入力の `gln` を使わずに計算します（ln Γ(a) の丸めが結果の誤差の大半を占めるため）。ln Γ(a) と違う値を `gln` に渡していた呼び出しは、結果が変わります。
  - `Stats_gamma` は、x が 171.624 を超えると `eno = false` にします（LREAL に収まりません）。これまでは、x が約 144 以上で jier が止まっていました。`Stats_binomial_coefficient` は、結果が LREAL に収まらないとき `eno = false` にします。
  - `Stats_poisson_pmf`・`Stats_poisson_cdf`・`Stats_binomial_pmf`・`Stats_beta` は、大きな引数で対数ガンマ関数（不完全ガンマ関数）を使います。これまでは、桁あふれで止まるか、0 や無限大を返していました。
- 線形代数（`src/linalg/`）。
  - `Matrix_eigenvalue_compute` は、対称行列だけを受け付けます。対称でない行列は `eno = false` にします（これまでは、誤った値を `eno = true` で返していました）。収束するまで巡回ヤコビ法を繰り返し、収束しなければ `eno = false` にします。これまでは、収束を確かめずに 50 回の回転で終わっていました（8×8 で非対角に 1.4e-3 が残りました）。
  - `Matrix_svd_decompose` は、片側ヤコビ法に変えました。ゼロの特異値は 0.0 で返し、その U の列は正規直交になるように補います。U・V の列の符号は、これまでと違うことがあります（特異値の降順は変わりません）。
  - `Matrix_norm_spectral` は、最大の特異値を返します。これまでは、3×3 以外でエラーになり、3×3 でも誤った値を返すことがありました（[1,-1,0; -1,1,0; 0,0,0.1] で 0.1。正しくは 2.0）。正方でない行列も受け付けます。行数と列数の小さい方が 32 を超えるとエラーです。
- `Vector_angle_from_cross_product`（`src/vector/dot.iec`）は、0 から π の角度を返します（`atan2(|a × b|, a・b)`）。これまでは `asin` を使っていて、鈍角が鋭角になっていました（3π/4 が π/4）。ノルムが 1e-15 未満のベクトルはエラーにしていましたが、成分がすべて 0 のときだけエラーにします。
- 乱数（`src/random/`）。
  - `Xorshift32_init` は、種 0 を `eno = false` にします（出力がすべて 0 になるため）。
  - `LFSR32_init` は、`poly` が 0 のとき `eno = false` にし、状態を変えません（最初の 32 ビットの後、出力がすべて 0 になるため）。
  - `MersenneTwister_initByArray` は、`seeds_length` が 1 から配列の要素数の範囲にないとき `eno = false` にします。種は配列の下限から読みます。
  - 初期化していない `MersenneTwister_t` は、参照実装（mt19937ar.c）と同じく、種 5489 で初期化してから乱数を返します。これまでは 0 を返し続けていました。
- エンコーディングと圧縮（`src/encoding/`・`src/compress/`）。
  - `base64decode`・`base64url_decode` の `offset` は、`dat` の下限からの位置です（`base64encode` と同じ）。これまでは絶対の添字として使っていたので、下限が 0 でない配列では、書く位置が変わります。出力が `dat` に収まらないとき、`offset` が負のときは `eno = false` にします。`base64decode` は、パディングのない入力（`'QQ'` など）を復号し、4 文字の組の 1 文字目で終わる入力（`'QUJDQ='` など）を `eno = false` にします。
  - `huffman_decode` は、ヘッダーを検査し、符号長が 32 を超える、`length` が 260 未満、元の長さが `dst` に収まらない、符号長が接頭符号にならないとき `eno = false` にします。`huffman_encode` は、`length` が -1 未満のときと、空の入力（`length = -1` で `offset` が末尾）を `eno = false` にします。
  - `bcd_encode` は、値が `digits` 桁に収まらないとき `eno = false` にし、`dat` に書きません。これまでは、桁数が奇数のときに余分な桁を書いていました（1234 を 3 桁で 12 34）。`bcd_decode` は、結果が DINT を超えるとき `eno = false` にします。
  - `bcd_encode` は、`digits` が `dat` の `offset` 以降のバイト数の 2 倍を超えるとき `eno = false` にします。これまでは、`digits := 2147483647` が桁あふれで真を返し、何も書きませんでした。`bcd_encode`・`bcd_decode` は、`offset` が極端に大きいときも、範囲外の参照にならず `eno = false` にします。
- コンテナ（`src/container/`）。
  - `RingBuffer` の `init` は、`buf_size` が 0 以下のとき `eno = false` にします。`enqueue`・`dequeue` は、`buf_size` が要素の配列より大きいとき、添字が範囲外のときに `eno = false` にします。要素は、配列の下限から数えた位置に置きます。
  - `RingBuffer_t` の `r_idx` は 0 から `buf_size - 1`、`w_idx` は `r_idx` から `r_idx + buf_size` に収まります（これまでは増え続け、約 2^31 回で桁あふれしました）。個数は `w_idx - r_idx`、要素の位置は `(r_idx + k) mod buf_size` のままです。以前の版が作った状態（保持変数など）は、初期化し直してください。
  - `ringbuffer_template.iec` は、取り込みの最後に、名前を作るマクロ（`RingBuffer_init` など）を `#undef` します（ほかのテンプレートと同じ）。include の後でこれらのマクロを使っているコードは、具体化した名前（`RingBuffer_lreal_init` など）に変えてください。
  - `HashMap_equals` は、個数が同じでキーが違うとき、`eno = true` で偽を返します。これまでは `eno = false` でした。
- `String_indexOf`・`String_lastIndexOf`（`src/string_lib/string_lib.iec`）は、検索する文字列が空のとき、位置を 0 から文字列の長さの範囲に丸めます（JavaScript と同じ）。これまでは、範囲外の位置や負の位置をそのまま返していました。
- `Array_copy_x`（`src/array/copy_template.iec`）は、`n` が -1 未満のとき、添字が末尾の 1 つ先を超えるときに、`eno = false` で 0 を返します。これまでは -1 を `eno = true` で返すことがありました。
- `src/encoding/hex.iec` の内部の補助関数 `hex_nibble` を `private_hex_nibble` に改名しました（16 進の 1 文字を 0〜15 に変える関数です。名前が `private_` で始まらないので、公開の関数に見えていました）。`hex_nibble` を直接呼んでいるコードは、同じ処理（`0`〜`9`・`A`〜`F`・`a`〜`f` を 0〜15 に、それ以外を -1 にする）を自分で持ってください。16 進の文字列をバイトの並びに変えるだけなら、`hexdecode` を使えます（2 文字ずつ変えます）。
- 重複していた公開の POU と、使われていない型を削除しました。
  - `Stats_variance_two_pass`（`src/stats/descriptive/variance.iec`）: `Stats_variance_ddof` と同じ処理でした。`Stats_variance_ddof` に変えてください（引数は同じです）。
  - `Vector_utils_normalize`（`src/vector/utils.iec`）: `Vector_normalize_l2`（`src/vector/norms.iec`）と同じ処理でした。`Vector_normalize_l2(vector, result)` に変えてください。`tolerance` の入力はありません（しきい値は 1e-15 です）。
  - 型 `Stats_welford_state`（`src/stats/sequences/accumulate.iec`）: どこからも使われていませんでした。
- 使っていない include を削除しました。`src/linalg/`・`src/vector/` の 19 ファイルと `src/stats/descriptive/arithmetic_mean.iec` は `math/floor.iec` を、`src/stats/` の `mean.iec`・`mad.iec`・`mode.iec`・`accumulate.iec`・`rank.iec`・`correlation.iec` は、使っていない `array/copy.iec`・`array/sort.iec`・`sort_select.iec`・`variance.iec` を取り込まなくなりました。これらのファイルを include するだけで `Math_floor`・`Stats_sorted_copy`・`Stats_select_kth` などを使っていたコードは、定義しているファイルを自分で include してください。

### 修正 / Fixed

- `src/array/sort_template.iec` の `Array_quicksort_n`（`Array_quicksort` もこれを呼ぶ）が、並びによっては配列の一部を整列しないまま `eno = true` で終わる不具合を直しました。分割した 2 つの範囲の大きさを、範囲の右端ではなく配列全体の右端と比べていたため、内部のスタック（64 段）があふれ、あふれた範囲を捨てていました。
- `src/stats/descriptive/mean.iec` の `Stats_mean_axis` で、結果の配列の大きさの判定が逆になっていた不具合を直しました。結果の配列が列（行）の数より大きいとエラーになり、小さいと配列の範囲外に書いていました。列（行）の数より小さいときにエラーにします。
- `src/stats/inference/effect_size/effect_size.iec` で、DINT の要素数に `lreal_to_dint` を掛けていた箇所を直しました（`dint_to_lreal` にするか、変換をやめました）。結果は変わりません。
- `src/sys.iec` の `Console_initialize`・`Console_print` が、説明どおり真を返すようにしました（戻り値を代入していなかったので、偽を返していました）。
- `src/sys_conv.iec` の `jiec_time_remainder` が、`unit` が 0 以下のときに終わらない不具合を直しました。`value` をそのまま返します。
- `MersenneTwister` などの `nextIntInRange` が、DINT の全範囲（-2147483648 〜 2147483647）でゼロ除算になる不具合を直しました。幅を 2^32 を法として計算します。これまで使えていた範囲の結果は変わりません。
- `Matrix_eigenvalue_compute`・`Matrix_svd_decompose`・`Matrix_norm_spectral`・`Vector_angle_from_cross_product` が、要素が極端に大きい（小さい）ときに、2 乗の桁あふれ（下位桁あふれ）で誤った値を返さないようにしました。最大の要素で割ってから計算します。
- `Stats_student_t_cdf` が、自由度や |t| が極端に大きいときにも精度を保つようにしました。
- 特殊関数とカイ二乗分布の、引数が極端なときの精度を上げました（確かめたのは jier だけです。非正規化数を使う計算は、ターゲットが非正規化数を扱えることを前提にしています）。
  - `Stats_lgamma` は、正のすべての引数（非正規化数を含む）で値を返します。これまでは、x が約 3.2e-16 より小さいと `eno = false` にしていました。そこでは ln Γ(x) = -ln(x) - ln Γ(1 - x) で計算します。
  - `Stats_beta` は、大きな引数でも桁落ちしないように計算します（R の `lbeta` と同じ方法。`Stats_beta(0.5, 1e15)` は 5.60e-8）。6.0.0 では、上の「互換性に影響する変更」のとおり、大きな引数で桁あふれしていました。小さな a・b でも値を返し、結果が LREAL に収まらないときだけ `eno = false` にします。`Stats_beta_incomplete` も、a・b のどちらかが 10 以上のとき同じ方法を使い、精度が上がります。
  - `Stats_chi_square_pdf`・`Stats_chi_square_cdf` は、自由度が 2^-1021 以上なら正しい値を返します（6.0.0 では、約 6.4e-16 より小さい自由度で誤った値を返していました）。自由度が 2e-3 より小さいときは、専用の式で計算します。`Stats_chi_square_ppf` は、その CDF を使って計算します。x が LREAL の最小の値（約 4.9e-324）のとき、`Stats_chi_square_cdf` が 0 を返していたのを直しました。
  - `Stats_beta_incomplete`（x が 1 に近く、b が小さいとき）は、精度が大きく落ちます（相対誤差が数 % から 100 % 近くになることがあります）。受け付ける範囲は変えず、説明に測った値を書きました。
  - `Stats_chi_square_ppf` が、p が 1 にごく近いときにも相対精度を保つようにしました。6.0.0 では、CDF（1 - Q で計算します）が p になる x を探していたので、1 - p を約 1e-16 の絶対精度でしか区別できず、p が 1 に近いほど大きく外れていました（jier で、df = 1、p = 1 - 1.1e-16 で 20.41。正しくは 68.763。df = 1e-3、p = 1 - 1e-15 で 5.62。正しくは 47.468）。p > 0.5 では、上側の確率 Q(df/2, x/2) = 1 - p を解きます（1 - p は p >= 0.5 で丸め誤差なしに求まります）。Q は、x/2 >= df/2 + 1 では `Stats_gammaincc` の連分数、それより小さい x では、自由度が 2e-3 以上なら 1 - P（Q は 2e-4 以上）、2e-3 未満なら専用の級数で計算します。jier で測った相対誤差は、p = 1 - 1e-15 と p = 1 - 1.1e-16 で、自由度 1e-14〜1000 に対して 4e-15 未満、p が 0.5〜1 - 1.1e-16 の全体で、自由度 0.05 以上なら 3e-14 未満、それより小さい自由度でも 4e-13 未満です。p <= 0.5 では、これまでどおり CDF = p を解きます（上の項目の CDF を使います）。
  - `Stats_gamma` が、0 にごく近い x でも値を返すようにしました。6.0.0 では、sin(πx) が 1e-15 未満になる x（約 3.18e-16 未満）を `eno = false` にしていました。x < 1e-8 では Γ(x) = Γ(1 + x) / x = 1/x - 0.5772156649015329 + 0.9890559953279725x で計算します（jier で測った相対誤差は 2e-16 未満）。`eno = false` にするのは、結果が LREAL に収まらない x <= 2^-1024（約 5.56e-309。非正規化数）だけです。
- `src/stats/inference/tests/test_core.iec` の `Stats_p_value_chi_square_right` が、小さな p 値でも相対精度を保つようにしました。6.0.0 では `1 - Stats_chi_square_cdf` で計算していたので、CDF が 1 に丸まる裾では p 値が 0 になり、小さな p 値は絶対精度（約 1e-16）しか持ちませんでした（chi_sq = 100、df = 1 で 0。正しくは 1.5239706048321052e-23）。chi_sq >= df + 2 では、上側の正則化不完全ガンマ関数 Q(df/2, chi_sq/2) を `Stats_gammaincc` の連分数で直接計算します（chi_sq = 100、df = 1 で 1.5239706048320995e-23。jier で測った相対誤差は、df が 100 以下で 5e-14 未満）。chi_sq < df + 2 では、これまでどおり `1 - Stats_chi_square_cdf` です。受け付ける引数とエラーは `Stats_chi_square_cdf` と同じです。これを呼ぶ `Stats_chi_square_gof`・`Stats_chi_square_independence`・`Stats_jarque_bera` の p 値も、裾で同じように変わります。それ以外の値は丸め誤差の範囲でしか変わりません。
- 処理を速くしました（結果は変わりません）。jier での計測で、`Stats_covariance_matrix` は 1000 行 × 8 列で約 5 倍（列ごとの平均を 1 回だけ計算し、対称な半分だけを計算します）、`Stats_median` は要素数が偶数のとき約 2 倍（`Stats_select_kth` が作業用の配列に残す整列済みの並びを使います。この並びを `Stats_select_kth` の説明に明記しました）、`Stats_quantiles`・`Stats_iqr`・`Stats_quartiles_desc` は約 3 倍（並べ替えを 1 回にしました）です。
- `scripts/run_tests.py --output-dir` が、コンパイルの前に古い XML を消すようにしました。jiecc が XML を書かなかったときに、前回の XML が残っていて成功に見えることがありました。
- 添字の範囲の検査と配列の要素の参照を、1 つの `and` / `or` の式に書いていた箇所を、検査の後で参照する形に直しました。ST は `and` / `or` の右側を評価しないことを保証しないので、両側を評価する PLC では範囲の外の要素を読んでいました。対象は `rle_encode`（`src/compress/rle.iec`）、`Stats_mode`（`src/stats/descriptive/mode.iec`）、`Stats_rankdata`（`src/stats/sequences/rank.iec`）、コンテナのテンプレート `linkedlist`・`linkedhashmap`・`linkedhashset` です。結果は変わりません。
- Sysmac Studio で `Matrix_norm_spectral`・`Matrix_svd_decompose`・`Matrix_eigenvalue_compute`・`Vector_angle_from_cross_product`・`String_lastIndexOf` がビルドできなかった不具合を直しました。`max` / `min` の引数に関数の呼び出し（`max(scale, abs(a[i, j]))`、`max(0, min(position, l))` など）を書いていたため、「入力パラメータの型の組み合わせが不正です」になっていました。内側の呼び出しを一時変数に入れてから渡します。結果は変わりません。

### その他 / Other

- README.md の誤りを直しました。Release の zip は 5.0.0 以降です（4.1.0 以降と書いていました）。JiecUnit のサブモジュールが要るのはテストだけです（一部のライブラリが依存すると書いていました）。目次の compress・container・control の順を本文に合わせました。
- Pull Request の L4 の欄が、keyence を宣言したファイルが include するファイル（`sys.iec` など）を変更したときにも要ることを、CONTRIBUTING.md とテンプレートに書きました（`scripts/check_pr_body.py` の動作は変わりません）。
- 上の修正ごとにテストを足しました。README.md に、`Matrix_eigenvalue_compute` が対称行列を前提にすること、`Matrix_norm_spectral` の大きさの上限、ringbuffer の `buf_size` の条件を書きました。`samples/ringbuffer_recent_values/README.md` から、添字が桁あふれする注意を消しました。
- `test/encoding/test_base64.iec` の、ASCII でない文字列リテラルを使う確認は、jier のときだけ行います（PLC の開発環境では確かめていません）。
- `base64decode`・`base64url_decode` の説明に、復号が途中で失敗したとき、そこまでに復号したバイトが `dat` に残ることを書きました（動作は変わりません）。`Xorshift32_t`・`LFSR32_t` の説明に、初期化していない状態では 0 を返し続けることを書きました。
- `src/array/array.iec` から、どのターゲットでも使われない分岐（`_JIECC` が未定義のときの定義）を削除しました。`src/stats/`・`src/linalg/` の使っていない局所変数を削除しました。動作は変わりません。
- テストを直しました。p 値などの許容幅が広かった確認（Jarque-Bera、相関の検定、`test_mad.iec`）を 1e-9 にしました。`test/test_sys_conv.iec` は、コメントにしていた確認（`lreal_to_string`、負の時間の `time_to_literal`）を動く形で戻し、定数どうしの比較と、古い JiecUnit 向けの条件を消しました。
- README.md の hashset・stack の例に、利用者が用意する `Dint_equals`・`Dint_hash` の定義と、`HashSetCapacity` を足しました（これまでの例は、そのままではコンパイルできませんでした）。
- `docs/roadmap.md` を、未決の事項（D-1・D-9・D-10）だけにしました。済んだ計画は、この変更履歴と Git の履歴にあります。
- 5.0.0 の節の件数の誤りを直しました（日本語のコメント・doc プラグマ 1,139 → 1,138、キーエンスの名前の制約 54 → 35）。4.0.0 の「既知の問題」に、5.0.0 で解消したことを書きました。
- `main` 宛ての Pull Request（リリース）では、`lint-baseline` の検査をしません（`pr-body` と同じ扱い。`.github/workflows/pr-checks.yml`）。
- 分布と特殊関数のテスト（`test/stats/distributions/`）の期待値を、130 桁の参照計算で計算し直し、許容幅を、期待値に対して相対 1e-10 程度にしました（396 件。これまでは 1e-3 程度のものがありました）。PLC の数学関数が jier と末尾の桁で違っても通るように、jier で測った誤差（相対 3e-13 以内）より緩くしてあります。これまでの期待値のうち 22 件は近似値か誤った値でした（自由度 1000 の t 分布に正規分布の値を使っていた、など）。
- `Stats_normal_variance` の `mu`、`Stats_normal_mean` の `sigma`、`Stats_student_t_mean` の `df` が結果に影響しないこと（分布のほかの関数と引数を揃えるために受け取ること）を、説明に書きました。
- `src/encoding/` の 16 進の数字の表を、`hex.iec` のマクロ 1 か所にまとめました（`hexencode`・`json_escape`・`percentencode` が同じ表を別々に持っていました）。コンパイルした結果は変わりません。
- `src/hash/` の 16 進の数字の表（小文字）を、新しいファイル `src/hash/hash_private.iec` のマクロ 1 か所にまとめました（CRC-16・CRC32・MD5・SHA-1・SHA-256・SHA-512 が同じ表を別々に持っていました）。このファイルは POU を持たず、単独ではコンパイルしません。各ファイルのコンパイル結果は変わりません。
- `scripts/lint.py` を速くしました（約 4.8 秒 → 約 1.0 秒、`--xml-dir` を付けて約 13.8 秒 → 約 4.4 秒）。1 回の実行で各ファイルを 1 回だけ読み、検査の結果は変わりません。
- テストの先頭から、JiecUnit 4.2 より古い版を止める条件（142 ファイル）と、`docs/roadmap.md` の済んだ節への参照（11 ファイル）を消しました。
- `src/sys_conv.iec` に、JiecUnit の `sys/sys_conv.iec` にある注記 2 つを戻しました（動作は変わりません）。
- `scripts/run_tests.py` は、jiecc が終了コード 0 で終わっても XML を書いていなければ、コンパイルの失敗とみなします（これまでは `--output-dir` を付けたときだけでした）。
- CONTRIBUTING.md に、CI が動く条件（`develop` への直接の push では動かない）を書きました。
- Sysmac Studio がビルドで拒む 2 つの書き方を、`scripts/lint.py` の規則（どちらもエラー）にしました。`omron-nested-minmax` は `max` / `min` / `limit` の引数の中の関数の呼び出しを、`omron-subnormal-literal` は非正規化数の実数リテラル（0 でなく、絶対値が `2.2250738585072014e-308` より小さい。Sysmac Studio は「値が範囲外です」で拒む）を検出します。テストの同じ箇所も直しました。`test/fft/test_transform.iec`・`test/linalg/decomposition/test_svd.iec` は `max` の中の `abs` を一時変数に入れ、`test/math/`（`fmod`・`sign`・`trunc`）と `test/stats/distributions/`（カイ二乗分布・特殊関数）は、非正規化数の引数・期待値・許容幅を、実行時に 2^-1074（`2.2250738585072014e-308 / 4503599627370496.0`）の整数倍として計算します。値は元のリテラルと同じで、確かめる内容は変わりません。
- この節の修正は、jier（Jiecc 9.6.0）で確かめました。Sysmac Studio と KV Studio では確かめていません。
- サブモジュール `vendor/jiecunit` を JiecUnit v8.0.0 から v8.2.0（コミット e00f4c3）に更新しました。JiecUnit v8.2.0 の `sys/` の修正（`Console_initialize`・`Console_print` が true を返す、`jiec_time_remainder` が 0 以下の単位で回り続けない）は、JiecLib の `src/sys.iec`・`src/sys_conv.iec` に既にあります。JiecUnit v8.2.0 が `sys/sys_conv.iec` から削除した定義は、JiecLib の `src/sys_conv.iec` には残したままです（JiecLib の `src/` は JiecUnit の `sys/` より先にインクルードパスにあります）。そのうち KEYENCE の変換マクロ（`udint_to_dword` など）は、JiecLib のライブラリが使います。
- JiecUnit v8.2.0 と Jiecc 9.4.0・9.6.0・9.8.0 で、`python scripts/run_tests.py` のすべての検査が通ることを確認しました。README.md の「必要環境」に書きました。

## [6.0.0] - 2026-11-15

### 互換性に影響する変更 / Breaking changes

- サブモジュール `vendor/jiecunit` を JiecUnit v7.0.0 から v8.0.0（コミット e314106）に更新し、`src/sys.iec`・`src/sys_config.iec`・`src/sys_conv.iec` に JiecUnit v8.0.0 の `sys/` の変更を取り込みました。必要な Jiecc は 9.4.0 以降のままです。JiecLib の `src/` は JiecUnit の `sys/` より先にインクルードパスにあるので、JiecUnit v8.0.0 が使う関数とマクロも JiecLib の `sys` に要ります。
  - `src/sys_conv.iec` の `time_to_string_sec`（秒の小数 `5405.25s` の形）を削除し、`time_to_literal`（IEC 61131-3 の時間リテラルの形 `T#1h30m5s250ms`）に置き換えました。`time_to_string_sec` を使っているコードは、`time_to_literal` に変え、出力の形の違いに合わせてください。
  - `src/sys_conv.iec` に、TIME の和と差 `jiec_add_time`・`jiec_sub_time`（マクロ）、TIME を単位で割った商と余り `jiec_time_quotient`・`jiec_time_remainder` を追加しました。
  - `src/sys.iec` の `Console_t` に、行バッファが一巡したことを示す `full` と、古い行を上書きしたことを示す `wrapped` を追加しました。`Console_t` の初期値を手で書いているコードは、この 2 つを加えてください。`src/sys.iec` に、標準の `find` を呼ぶ `jiec_find`（マクロ）と、文字列を ST のリテラルの形にする `jiec_quote` を追加しました。
  - `src/sys_config.iec` の `STRING_MAX_SIZE`・`CONSOLE_MAX_ROWS`・`CONSOLE_MAX_COLS` を、`-D NAME=VALUE` で上書きできるようにしました。
- `test/test_sys_conv.iec` のテスト `test_time_to_string_sec` を `test_time_to_literal` に改め、`time_to_literal` の出力を確かめるようにしました。

### 追加 / Added

- 高速フーリエ変換（FFT）のライブラリ `src/fft/` を追加しました。複素数の FFT と逆変換（`Fft_forward`・`Fft_inverse`）、実数の信号の FFT と逆変換（`Fft_rfft`・`Fft_irfft`。片側の N/2 + 1 点）、スペクトルの振幅・パワー・位相（`Fft_amplitude`・`Fft_power`・`Fft_phase`）、窓関数（`Fft_window_rectangular`・`Fft_window_hann`・`Fft_window_hamming`・`Fft_window_blackman`・`Fft_window_flattop`）と窓の係数の平均（`Fft_window_gain`）です。点の数は 2 のべき乗で、定義と正規化は NumPy と同じです（順変換は 1 倍、逆変換は 1/N 倍）。どの関数も 1 回の呼び出しで終わります。仕様は README.md の「fft」の節にあります。テスト（`test/fft/test_transform.iec`・`test/fft/test_spectrum.iec`・`test/fft/test_window.iec`）は jier で実行でき、利用例 `samples/fft_vibration/` もあります。

### その他 / Other

- JiecUnit v8.0.0 と Jiecc 9.4.0・9.6.0 で、`python scripts/run_tests.py` のすべての検査が通ることを確認しました。README.md の「必要環境」に書きました。
- `src/sys.iec` の `jiec_quote` の入力の名前は、JiecUnit の `s` ではなく `source_text` にしました（1 文字の名前は、キーエンス・三菱の命名規則に当たるため）。`jiec_quote`・`jiec_time_quotient`・`jiec_time_remainder` のテスト（`test/test_sys.iec`・`test/test_sys_conv.iec`）を JiecUnit から移しました。

## [5.0.0] - 2026-11-08

### 互換性に影響する変更 / Breaking changes

- 必要な Jiecc を 9.2.0 以降から 9.4.0 以降に変更しました。Jiecc 9.4.0 未満では、`src/sys.iec` の `{#error}` で前処理が止まります（`JiecLib requires Jiecc 9.4.0 or later.`）。`src/`・`test/`・`samples/` の 47 ファイルにあった同じ版の確認は、どれも `src/sys.iec` を取り込むので、取り除きました。
- サブモジュール `vendor/jiecunit` を JiecUnit v6.0.0 から v7.0.0 に更新しました。JiecUnit v7.0.0 は Jiecc 9.4.0 以降を必要とします。jier（`jiecc --run`）では、テストが終わると `halt` でスキャンを止めるので、`--max-cycles` まで回り続けなくなり、終了コードがテストの結果を反映します（全テストが合格なら 0、失敗があれば 1）。

### 追加 / Added

- math に 13 個の関数を追加しました（1 関数 1 ファイル）。丸めの `Math_ceil`・`Math_trunc`・`Math_round`・`Math_roundHalfEven`・`Math_roundTo`、`Math_clamp`・`Math_lerp`・`Math_sign`・`Math_hypot`・`Math_fmod`、整数の `Math_gcd`・`Math_lcm`、比較の `Math_isClose` です。テストは `test/math/test_<名前>.iec` で、すべて jier で実行できます。NaN と無限大を渡したときの結果は未定義です。
- hash に CRC-16（`CRC16_modbus`・`CRC16_ccittFalse`・`CRC16_xmodem`・`CRC16_toHex`）とチェックサム（`Checksum_sum8`・`Checksum_xor8`・`Checksum_lrc`）を追加しました。Modbus RTU・シリアル通信の電文に使えます。テスト（`test/hash/test_crc16.iec`・`test/hash/test_checksum.iec`）は jier で実行できます。
- ライブラリの使い方を示す利用例 `samples/` を追加しました（ハッシュマップの具体化、リングバッファ、乱数による工程の変動、Modbus RTU の CRC）。README.md の「利用例（samples）」から参照できます。`scripts/run_tests.py` は、`samples/` の、先頭コメントに `$ jiecc` の行があるファイルもコンパイルします。
- 信号処理のライブラリ `src/signal/` を追加しました。`Signal_deadband`（不感帯）、`Signal_lowPass`（一次遅れ）、`Signal_rateLimiter`（変化率の上限）、`Signal_hysteresis`（ヒステリシス付き比較）と、テンプレートの移動平均（`moving_average_template.iec`）・メディアンフィルタ（`median_template.iec`）です。テスト `test/signal/test_signal.iec` は jier で実行でき、利用例 `samples/moving_average/` もあります。
- 補間テーブルのライブラリ `src/interp/` を追加しました。`Interp_linear1d`（折れ線の線形補間。使う点の数・外挿の有無を指定できる）と `Interp_linear2d`（2 次元テーブルの双線形補間）です。テスト `test/interp/test_interp.iec` は jier で実行できます。
- GitHub の Release を公開すると、`src/` の XML をターゲットごとの zip（`jieclib-X.Y.Z-omron.zip`・`jieclib-X.Y.Z-keyence.zip`）にして添付する workflow（`.github/workflows/release.yml`）を追加しました。Jiecc を用意しなくても、XML を取り込めます。zip には、使った Jiecc の版と取り込みの注意が入ります。
- 制御のライブラリ `src/control/` を追加しました。`Control_pid`（並列形の PID。出力の上下限、アンチワインドアップ、手動・自動の切替、微分先行、不完全微分）と `Control_ramp`（ランプ）です。テスト `test/control/test_control.iec` は jier で実行でき、利用例 `samples/pid_loop/` もあります。

### 修正 / Fixed

- `Math_floor` が、絶対値が 2^63 以上の値で誤った値を返す不具合を直しました（例: `Math_floor(1.0e19)` が `-8.446744073709552e+18`、`Math_floor(1.0e300)` が `0.0` を返していました）。`lint` に変換して切り捨てていたため、`lint` の範囲を超える値であふれていました。絶対値が 2^52 以上の `lreal` は必ず整数なので、その値をそのまま返します。テストは `test/math/test_floor_large.iec` です。
- `MersenneTwister_nextPoisson` と `Xorshift32_nextPoisson` は、`lambda` が 500 を超えると `eno := false` を返すようにしました。これまでは上限がなく、`lambda` が約 745 を超えると `exp(-lambda)` が 0 になり、`lambda` と関係のない値を返していました。また、1 回の呼び出しで約 `lambda + 1` 個の乱数を使うため、`lambda` が大きいとタスクの周期を圧迫します。

- `String_remove` と `String_substitute` は、削除・置換する文字列（`del`・`old`）が空のとき、入力の文字列をそのまま返すようにしました。これまでは、`find(s, '')` が 0 を返すまで繰り返していたため、`find` が空の文字列に 0 以外を返す環境（jier は 1 を返す）では、1 回の呼び出しが終わりませんでした。PLC では、1 周期の中で終わらない処理になります。テストは `test/string_lib/test_string_empty_search.iec` です。`test/string_lib/test_string_lib.iec` も jier で最後まで実行できるようになりました。

- `MersenneTwister_next` と `Xorshift32_next` は、`bits` が 1〜32 の範囲外のとき `eno := false` を返すようにしました。生成器の状態は変えません。これまでは範囲を確かめずに `shr(x, 32 - bits)` を計算していました。

### その他 / Other

- JiecUnit v7.0.0 でテストが jier を止めるようになったので、`scripts/run_tests.py` と CI を次のように変えました。
  - テストの実行は、標準出力の集計行に加えて `jiecc --run` の終了コードも見て、0 以外なら失敗にします。
  - ライブラリのテストを 1 つにまとめるファイル（`test/container/test_container.iec` など 9 ファイル。自分ではテストを定義せず、テストファイルを読み込むだけ）は、まとめるファイルがすべて実行の対象にあるとき、jier では実行しません（コンパイルはします）。同じテストを 2 回実行していたためで、全テストの実行時間が短くなります。
  - 既定の `--timeout` を 1800 秒から 300 秒に下げました。1 周期の中で終わらないテストは、この時間で止めて失敗にします。テストの実行の行に、ファイルごとにかかった秒数（`[12.3 s]`）を表示します。1 つのテストファイルは、jier で単独で実行して 60 秒以内に終わるようにします。`--max-cycles`（既定 2000）は、`halt` に届かないテストを止めるための上限として残しました。
  - jier で必ず通すテストファイルとその周期数の一覧、それを読むオプション、周期数の測定の記録を削除しました。どれもこの版で追加したもので、リリースしていません。
  - CI の `run-required` ジョブと、参考扱い（`continue-on-error`）だった `run` ジョブを、1 つの `run` ジョブにまとめました。全テストを jier で実行し（1 ファイルあたり `--timeout 300`）、1 つでも失敗すると CI を失敗にします。`scripts/run_tests.py` と `scripts/lint.py` の単体テストも、このジョブが jiecc を使って実行します。
- `src/sys.iec` の `{#if _JIER}` を `{#ifdef _JIER}` に変えました。`-Wundef` を付けても、jier 以外のターゲットで `_JIER` が未定義である旨の警告（`PP54`）が出ません。
- `scripts/run_tests.py` は、`jiecc --help` に `--allow-narrowing` があれば（Jiecc 9.4.0 以降）、`jiecc --run` にそれを付けます。Jiecc 9.4.0 から jier は型の不一致で止まり、OMRON の `LEN` の戻り値 UINT を変換する `uint_to_dint(len(s))` が、jier の `len`（DINT）では縮小になって `string_lib` を使う 12 ファイルが止まっていました。それより前の Jiecc では何も付けません。
- 対応ターゲットの宣言を整理しました。ソースとテストで食い違っていた `keyence` の宣言を外しました（`src/array/array.iec`・`src/array/sort.iec`、`test/math/test_floor.iec`・`test/math/test_atan2.iec`、`test/test_sys.iec`・`test/test_sys_conv.iec`）。KV Studio で確かめた記録がないためです。確かめた後で、ソースとテストの両方に宣言を戻します。CI は、これらを keyence ではコンパイルしなくなります。
- README.md に「対応ターゲット」の節を設け、ライブラリごとの宣言の表（`scripts/target_table.py` で作り、CI が一致を確かめる）と、開発環境で確かめた結果の表を載せました。三菱電機（mitsubishi）には対応しないことを明記しました。
- lint に `target-consistency`（同じライブラリのソースとテストで、宣言したターゲットが同じ）を追加しました。
- `scripts/lint.py` を追加しました。CONTRIBUTING.md と AGENTS.md の規約のうち、ソースを読んで判定できるもの（キーワードなどの小文字、doc プラグマの書き方・引用符・有無、`continue` と `/* */` の禁止、コメントの英語、テストの `// Fact:`）を検査します。既存の警告（日本語のコメント・doc プラグマ 1,138 件、`// Fact:` のないテスト 273 件）は `scripts/lint_baseline.json` に一覧として記録し、一覧にない警告だけを失敗にします。`scripts/test_lint.py` がその単体テストです。
- 規約に合わせて、既存のソースを直しました。動作は変わりません。
  - 大文字のキーワードと真理値（`OR` 2 か所、`TRUE` 2 か所）と、大文字の標準関数の名前（`COS`・`SQRT`・`SIN`・`LN`・`EXP`・`ASIN` の 18 か所）を小文字にしました。
  - doc プラグマの書き方を `(*{doc ...}*)` に揃えました（`{doc ...}`・`{doc: ...}`・`(*{doc: ...}*)` の 49 か所。6 ファイル）。生成される XML の `Documentation` は変わりません。
- Pull Request のテンプレート（`.github/pull_request_template.md`）を追加しました。CI で確かめられない、Sysmac Studio のシミュレータ（L3）と KV Studio（L4）での実行の結果を書く欄があります。
- CI に次のジョブを追加しました。
  - `ci.yml` の `lint`: `scripts/lint.py` とその単体テストを実行します。
  - `pr-checks.yml`（新しい workflow）の `lint-baseline`: Pull Request が `scripts/lint_baseline.json` に項目を足していたら失敗にします。規則を見直す Pull Request は、ラベル `lint-baseline-reset` で比較を省略します。
  - `pr-checks.yml` の `pr-body`: `src/` を変更した Pull Request の本文に L3 の結果が、keyence を宣言したファイルを変更した Pull Request の本文に L4 の結果が書かれていなければ失敗にします（`scripts/check_pr_body.py`）。宛先が `main` の Pull Request は対象外です。
- `scripts/run_tests.py` を直し、拡張しました。
  - 時間切れのときに、jiecc が起動した子のプロセスが残り、`run_tests.py` が終わらなくなる不具合を直しました。jiecc は、起動したプロセスが実際に処理する子のプロセスを起動するため、時間切れのときは、子を含むプロセスの木ごと終了させます。
  - 既定の `--max-cycles` を 100000 から 2000 に下げました。JiecUnit v7.0.0 ではテストが終わると jier が止まるので、`--max-cycles` は `halt` に届かないテストを止めるための上限です。
  - `[========] Running N tests.` の数と、実行したテストの数が合わないとき（周期数が足りないとき）も、失敗と判定するようにしました。
  - `--output-dir DIR`（生成した XML を残す）を追加しました。
- `scripts/lint.py` に `--xml-dir DIR` を追加しました。`run_tests.py --compile-only --output-dir DIR` でコンパイルした XML を読み、テンプレートが作る名前も含めて、名前と型の規則（`left` などの予約語、`p_` の接頭辞、可変長配列は `var_in_out` だけ、構造体を返す関数、エイリアス型、64 バイトを超える POU 名、キーエンスの名前の制約）を検査します（`scripts/lint_xml.py`）。既存のコードの違反は、キーエンスの名前の制約の 35 件（警告。`scripts/lint_baseline.json` に記録）だけです。CI の `compile` ジョブが、コンパイルの後にこの検査を行います。
- テストのない公開の POU を検出する `scripts/pou_inventory.py` を追加しました。CI の `compile` ジョブが、コンパイルした XML で検査します。今テストのない 31 個（array の dint 版 8 個、stats の 16 個、random の 2 個、`Console_print`、`hex_nibble`、恒等変換 3 個）は、理由と一緒に `scripts/pou_inventory_allow.txt` に載せました。
- 乱数の分布のテスト `test/random/test_random_distribution.iec` を追加しました。各生成器の `nextIntInRange`・`nextRealInRange`・`nextBernoulli`・`nextGaussian`・`nextExponential`・`nextPoisson` について、固定したシードで 10,000 個を生成し、標本平均・標本分散・出現回数（カイ二乗）が理論値の許容幅に収まることを確かめます。このテストは jier でも実行できます。jier では 10,000 個で 669 秒かかるため、`_JIER` のときだけ 200 個にし、許容幅を同じ式（同じ 5 シグマ・1.0e-6 の水準）で計算し直しています。PLC のターゲットでは 10,000 個のままです。
- JiecUnit の `TEST_M`（複数の周期にわたるテスト）が jier で動くことを確かめるテスト `test/test_jiecunit_test_m.iec` を追加しました。
- テストのなかった公開の POU のテストを追加しました（array の dint 版 8 個、`stats.iec` の基本統計 13 個、`Stats_p_value_*` 3 個、`next(bits)` 2 個、`Console_print`）。`scripts/pou_inventory_allow.txt` に残るのは、内部の補助関数 `hex_nibble` と恒等変換 3 個だけです。
- この節（`[Unreleased]`）を設けました。変更は Pull Request ごとにこの節へ書き、リリースのコミットで見出しを `[X.Y.Z] - 日付` に置き換えます。

## [4.0.0] - 2026-11-01

### 互換性に影響する変更 / Breaking changes

- 必要な Jiecc を 5.14 以降（`test/` は 8.0.0 以降）から 9.2.0 以降に変更しました。Jiecc 9.2.0 では、POU の本体直下に ST の文を直接書けるようになったため、`{st}` / `{end}`（マクロ定義内の `${st$}` / `${end$}` を含む）の囲みを、`src/` と `test/` のすべてのソースから取り除きました。
- Jiecc 9.2.0 未満では、`src/sys.iec` などの `{#error}` で前処理が止まります（`JiecLib requires Jiecc 9.2.0 or later.`）。
- GitHub Actions の CI は最新リリースの Jiecc を取得して実行する方式のままです（9.2.0 以降が必要です）。

### 既知の問題 / Known issues

- jier（`jiecc --run`）でテストを実行すると、`test/` の 83 ファイルが失敗します。幅なしの `shl` / `shr` は `UNDEFINED_SYMBOL` で止まり、dint の `max` / `min` は `cannot marshal Python int ... LREAL` で止まります。Jiecc 8.0.0 でも同じ結果になるため、今回の変更による退行ではありません。PLC ベンダーの環境向けのコンパイルには影響しません。このため、CI の run ジョブが失敗しても、ライブラリが壊れているとは限りません。Jiecc の型推論が完成するまで、対応を保留しています。
  - 注記: この問題は 5.0.0 以降には当てはまりません。5.0.0 から、CI の `run` ジョブは全テストを jier で実行し、1 つでも失敗すると CI を失敗にします（5.0.0 の「その他」）。

### その他 / Other

- サブモジュール `vendor/jiecunit` を JiecUnit v5.0.0 から v6.0.0 に更新しました。JiecUnit v6.0.0 は `{st}` / `{end}` を使わず、Jiecc 9.2.0 以降を必要とします。JiecLib の必要な Jiecc のバージョンと揃います。README.md の記述も v6.0.0 に更新しました。

## [3.4.0] - 2026-10-18

### 修正 / Fixed

- jier（`jiecc --run`）は、関数を定義より前で呼び出すと `UNDEFINED_SYMBOL` で止まります。前方宣言は PLC ベンダーが対応していないため使わず、呼び出される関数を呼び出し元より前に置くように定義の順序を入れ替えました。本体とシグネチャは変えていません。移動した POU は次のとおりです。
  - `src/stats/descriptive/variance.iec`: `Stats_variance_ddof` を `Stats_variance` の前へ。
  - `src/stats/distributions/core/special_functions.iec`: `Stats_beta_continued_fraction` を `Stats_beta_incomplete` の前へ。
  - `src/container/linkedhashmap/linkedhashmap_template.iec`: `LinkedHashMap_copy` を `LinkedHashMap_upsert` の後へ。
  - `src/hash/crc32.iec`: `CRC32_string` を `CRC32_bytes` の後へ。
  - `src/hash/md5.iec`: `MD5_string` を `MD5_bytes` の後へ。
  - `src/hash/sha1.iec`: `SHA1_string` を `SHA1_bytes` の後へ。
  - `src/hash/sha256.iec`: `SHA256_string` を `SHA256_bytes` の後へ。
  - `src/hash/sha512.iec`: `SHA512_string` を `SHA512_bytes` の後へ。
- `test/array/test_array.iec` に `{#include <array/array.iec>}` を戻しました。コミット 81990e9 で消えていたため、マクロと関数を include より前で使っていました。

### その他 / Other

- `VERSION` ファイルを追加しました。JiecLib のバージョン（`MAJOR.MINOR.PATCH`）を 1 行で記録します。リリースのコミット（`release vX.Y.Z`）でだけ更新します。
- サブモジュール `vendor/jiecunit` を JiecUnit v4.2.0 から v5.0.0 に更新しました。v4.2.0 では jier の実行が `JiecTest_currentCycle` の `UNDEFINED_SYMBOL` で止まります。JiecUnit v5.0.0 のテストには Jiecc 8.0.0 以降が必要なため、README.md の必要環境に追記しました。
- 貢献者向けの文書を整理しました。
  - `CODING_RULES.md` の内容を、新しく追加した `CONTRIBUTING.md` に移し、`CODING_RULES.md` を削除しました。あわせて、規約中のコード例などの明らかな誤記を直しました。
  - AI エージェント向けのルールを `AGENTS.md` にまとめました。`CLAUDE.md` は `AGENTS.md` を読み込むだけになりました。
  - `CHANGELOG.md` と `SECURITY.md` を追加しました。
- `scripts/run_tests.py` を追加しました。`src/` のライブラリと `test/` のテストを、各ファイルの先頭コメントに書かれたターゲットでコンパイルし、jier（`jiecc --run`）でテストを実行して合否を判定します。
- GitHub Actions の CI（`.github/workflows/ci.yml`）を追加しました。`main` への push と、`main`・`develop` を宛先とする Pull Request（および手動実行）で、次を行います。
  - 追跡しているテキストファイルが UTF-8 BOM なし・LF であることの確認。
  - Windows と Linux のそれぞれで最新の Jiecc（Windows は https://www.graviness.com/iec_61131-3/jiecc.zip 、Linux は https://www.graviness.com/iec_61131-3/jiecc.tgz ）を取得し、すべてのライブラリとテストをコンパイル。
  - jier によるテストの実行。現在は、失敗しても CI を失敗にしません。
- `.github/dependabot.yml` を追加し、CI で使う actions の更新を Dependabot で確認するようにしました。
- README.md のテスト方法を、`scripts/run_tests.py` を使う手順に更新しました。
