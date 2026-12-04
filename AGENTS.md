# このフォルダでの作業

当直表を作るフォルダです。`instructions.md` の手順で進めてください。

- Python は `uv run --with pulp==2.8.0 python ...` で実行します。uv がない環境では `pip install -r requirements.txt` のあと `python ...` で実行します。
- PuLP は 2.8.0 を使います。4 系は計算プログラム（CBC）が同梱されておらず、そのままでは解けません。
- 出欠表の CSV には氏名が入っています。リポジトリにコミットしないでください。
- 動作確認は `uv run --with pulp==2.8.0 python solve_shift.py sample/chouseisan_sample.csv` で行えます。
