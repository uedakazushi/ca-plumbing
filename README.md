# 交円に沿う plumbing と三次元フロップ

2026-12-18 / v0.2。研究草稿。正本は [ca-plumbing の main](https://github.com/uedakazushi/ca-plumbing/tree/main)。

まず [研究方針](00_research_plan.md) と [作業指示](AGENTS.md) を読む。[研究ノート](notes.md) には座標変換の検算、模型の比較での注意、未解決の問題を置いた。

| 原稿 | 内容 | 状態 |
| --- | --- | --- |
| [主稿](papers/ca-plumbing.tex) | 交円の絡み数と三次元フロップの複比。通常多重点の標識付き実現、有限木の形式性、部分リンク手術と同変絡み数の復元 | 証明を記載した研究草稿。全 wrapped 圏の HMS は範囲外 |
| [独立稿 v0.1](papers/higher-dilation.tex) | 巻き付き深谷圏の零次代数と higher dilation。点の plumbing と線型 multi-bubble への応用 | 定理1.1、3.1に証明あり。定理5.2は仮定5.1に依存 |

[出発点は Xie–Li v2](https://arxiv.org/abs/2511.22837v2)。主稿の第7–13節は `papers/sections/` に分割してあり、引用文献はそれぞれの主ファイルに含めた。両稿とも未査読であり、引用した幾何的入力の証明を全て再検証したものではない。

## 主稿の結果を読む

- [有限木の判定](papers/sections/tree.tex) では、全ての貼合せ係数と各頂点のリンクの全 Milnor 不変量（反復を含む）の消滅が形式性と同値になる。
- [手術と加群](papers/sections/surgery.tex) では、標識付き核の圏から各部分リンクの手術後の基本群の完備群環と標識を取り出す。[四成分の二例](papers/sections/brunnian.tex) は真部分リンクと五項積が一致し、全成分の手術で区別できる。[三成分の無限族](papers/sections/depth.tex) は全ての真部分リンクが自明で、九項積が一致し、葉の置換を許しても高次で区別できる。
- [同変絡み数](papers/sections/eta.tex) では、二成分リンクで貼合せ係数と絡み数が零のとき、標識付き核の圏から Kojima–Yamasaki の関数を定数倍と対数変数の有理数倍を除き復元する。七項積の一致する無限族の区別には十九項までで十分である。ここで先頭の積の一致はいずれも次数一の矢の標準的な生成元を用いる。

## 再生成と検算

TeX Live の LuaLaTeX、LuaTeX-ja と日本語フォント、latexmk、AMS、mathtools、geometry、booktabs、hyperref、fix-cm を使用する。ルートで実行する。

```sh
latexmk -norc -r "$PWD/.latexmkrc"
python3 checks/verify.py
python3 checks/braid_check.py
python3 checks/higher_check.py
```

一稿だけ組む場合は latexmk の末尾に `"$PWD/papers/ca-plumbing.tex"` または `"$PWD/papers/higher-dilation.tex"` を付す。分割原稿は直接組版しない。LaTeX Workshop では ca-plumbing をワークスペースのルートとして開く。PDF と SyncTeX は build に出力する。生成 PDF は追跡しない。

検算は Python 3.9 以上の標準ライブラリだけを使い、入力はコード中で生成する。assert を使うので最適化を無効にして実行する。

[verify.py](checks/verify.py) は相異なる整数 0–5 からなる長さ 3–6 の順序付き配置について、局所二次形式を足して作った行列と、連続主小行列式・複比公式を有理数で比較する。さらに偶数の貼合せ係数による四枝の実現、五枝の補間障害、六次・八次巡回語の微分を検算する。

```text
configurations=1920 interval_minors=12720 cross_ratios=3960
A3_framings=190 five_branch_determinant=12 cyclic_derivatives=5 OK
```

[braid_check.py](checks/braid_check.py) は第11節の組紐を展開し、成分の削除、経線の二次・三次係数、関係のランクを有理数で検算する。二次のランクはともに 3、二次と三次を合わせたランクは順に 26, 27 となり、増大イデアルの三次の次数付き成分の次元は 41, 40 となる。

[higher_check.py](checks/higher_check.py) は第12節で d=5,…,12 の群交換子を非可換語に展開し、28 個の多項式について先頭語を検査する。第13節では n=1,…,100 の同変絡み数を指数から展開し、対数微分で得る級数の六次までと比の単調性を検算する。

## 確認の範囲

- 上記の有限検算を実行した。鎖の一般公式や Floer 理論、リンク群、巡回ホモロジーの証明の代用ではない。形式証明器は使用していない。
- 今回の実行環境に LuaTeX-ja と通常のフォント読込機構がなかったため、組版の点検は LuaLaTeX で article と Noto Serif CJK JP を使う一時的な互換クラスで実施した。正本のソースは標準の ltjsarticle を指定している。互換クラスは追跡しない。通常環境での改頁などは一致しないことがある。
- latexmk の両稿一括およびエディタ設定相当の個別コマンド、PDF、SyncTeX の出力、相互参照、引用、欠落字と紙面を確認した。標準 ltjsarticle 環境での再組版と VS Code の画面上の動作は未確認。
