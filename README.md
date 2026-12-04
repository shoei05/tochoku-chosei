# 当直調整さん

[調整さん](https://chouseisan.com/) で集めた希望から、当直表を作る Python スクリプトと、AI に渡す指示文です。ChatGPT の GPT「当直調整さん」（2024年5月公開）の中身を、自分の手元や好きな AI で動かせる形にしました。

紹介記事: <https://shoei05.com/articles/3055/>

## 流れ

1. `make_dates.py` で、調整さんに貼り付ける1か月分の日付を作る
2. 調整さんでスタッフに ◯・△・× を入力してもらう
3. 調整さんから出欠表を CSV でダウンロードする
4. `solve_shift.py` に CSV を渡し、当直表を CSV で受け取る

## 当直表の条件

| 条件 | 既定 | 変え方 |
|---|---|---|
| 毎日1人が当直する | 固定 | |
| 1人あたりの最大回数 | 4回 | `--max 5` |
| 1人あたりの最少回数 | 1回 | `--min 0` |
| 当直と当直のあいだにあける日数 | 2日 | `--gap 3` |
| × の日には割り当てない | 固定 | |
| △ の日はできるだけ避ける | 固定 | |
| 回数の差を小さくする | 固定 | |

条件を満たす表がないときは、全員が × の日や、人数と最大回数の不足を表示します。

## 使い方

### Claude Code や Codex で使う

このリポジトリを手元に置き、フォルダを開いて頼みます。手順は `AGENTS.md` と `instructions.md` に書いてあり、エージェントがそれを読んで進めます。

```
git clone https://github.com/shoei05/tochoku-chosei.git
cd tochoku-chosei
claude   # または codex
```

```
2027年1月の当直表を作りたい
```

日付の一覧を受け取ったら調整さんで希望を集め、ダウンロードした CSV をフォルダに置いて、ファイル名を伝えます。「Dさんは2回までにして」「土日は1人2回まで」のような要望も、そのまま頼めます。

### ChatGPT のプロジェクトで使う

1. ChatGPT でプロジェクトを作る
2. プロジェクトの設定（Project settings）の指示（Instructions）に、`instructions.md` の中身を貼り付けて保存する
3. プロジェクトのファイル（Sources）に、次の3つをアップロードする
   - `make_dates.py`
   - `solve_shift.py`
   - `PuLP-2.8.0.tar.gz`（[PyPI の PuLP 2.8.0 のページ](https://pypi.org/project/PuLP/2.8.0/#files) からダウンロード）
4. プロジェクトのチャットで「2027年1月の当直表を作りたい」と頼む
5. 調整さんからダウンロードした CSV を添付して送る

ChatGPT が Python を実行する環境には PuLP が入っていないので、ファイルで渡します。2026年12月4日に、添付した `PuLP-2.8.0.tar.gz` からインストールして当直表ができることを確かめました。

チャットの中で Python を実行できるほかの AI でも、同じ3つのファイルを添付し、`instructions.md` の中身を指示として貼り付ければ使えます。

### 自分のパソコンで実行する

[uv](https://docs.astral.sh/uv/) を使う場合:

```
uv run make_dates.py 2027 1
uv run --with pulp==2.8.0 python solve_shift.py 出欠表.csv
```

pip を使う場合:

```
pip install -r requirements.txt
python make_dates.py 2027 1
python solve_shift.py 出欠表.csv --max 4 --min 1 --gap 2 --out 当直表.csv
```

`sample/chouseisan_sample.csv` で試せます。

## 出欠表の形式

日程が縦、参加者が横に並んだ CSV を読みます。文字コードは UTF-8 と Shift_JIS のどちらでも読めます。表の上にあるイベント名と、下にあるコメントの行は読み飛ばします。

```
日程,Aさん,Bさん,Cさん
1/1 (金),◯,×,△
1/2 (土),×,◯,◯
```

## PuLP 2.8.0 を使う理由

[PuLP](https://github.com/coin-or/pulp) は、条件を式で書くと、条件を満たす組み合わせを探してくれる Python のライブラリです。2.8.0 には計算プログラムの CBC が同梱されていて、インストールするだけで解けます。2026年11月公開の 4.3.1 は CBC が同梱されておらず、別に用意する必要があります（2026年12月4日、Python 3.13 で確認）。

## 氏名の扱い

出欠表には氏名が入ります。AI にアップロードする前に、職場の決まりを確かめてください。調整さんの回答名を A、B、C のような記号にして集める方法もあります。

## ライセンス

MIT License
