# 45 Hoiku
保育士試験（筆記9科目）の無料の勉強アプリ。297問。https://45tools.github.io/hoiku/
- 問題：`src/q/*.txt`（書式は `src/q/README.txt`）と `src/questions.py`（最初の30問）。問題IDは学習記録と結び付くので変えない
- `python3 tools/build.py`：法令・指針の問題は `src/sources/` の原文、定説の問題は `src/refs/`（公開していない参考ページ）、音楽理論の問題は計算で照合し、合わなければ止まる。`--draft` は照合だけ。通れば `questions.js`・`manifest.json`・`sw.js` を書き出す
- `python3 tools/check_text.py`：条番号と、正解だけ長い問題がないかの点検（条約は「第○条」の書き方が違うため目で確認）
- 画面：`index.html`。版は `APP_VER`、試験日は `EXAMS`（日程の発表のたびに足す）。記録は端末の `h45_rec`・設定は `h45_set`
- 画面はスクロールなし。問題を足したら、320×568・375×553 などで `.fit` に `scr` が付かないか確かめる
- 過去問は載せない（全国保育士養成協議会が無断転載を禁止）
- 法令は 2026-04-01 時点（令和9年前期の出題基準）。次の試験の前に見直す
