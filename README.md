# 交円に沿う plumbing と三次元フロップ

2026-12-18 / v0.1。研究草稿。正本は [ca-plumbing の main](https://github.com/uedakazushi/ca-plumbing/tree/main)。

まず [研究方針](00_research_plan.md) と [作業指示](AGENTS.md) を読む。[研究ノート](notes.md) には座標変換の検算、模型の比較での注意、未解決の問題を置いた。

| 原稿 | 内容 | 状態 |
| --- | --- | --- |
| [主稿](papers/ca-plumbing.tex) | 交円の絡み数と三次元フロップの複比。通常多重点の標識付き実現、Milnor 不変量と星型の形式性 | 証明を記載した研究草稿。全 wrapped 圏の HMS は範囲外 |
| [独立稿](papers/higher-dilation.tex) | 巻き付き深谷圏の零次代数と higher dilation。点の plumbing と線型 multi-bubble への応用 | 定理1.1、3.1に証明あり。定理5.2は仮定5.1に依存 |

[出発点は Xie–Li v2](https://arxiv.org/abs/2511.22837v2)。主稿の第7–9節は `papers/sections/` に分割してあり、引用文献はそれぞれの主ファイルに含めた。両稿とも未査読であり、引用した幾何的入力の証明を全て再検証したものではない。

## 再生成と検算

TeX Live の LuaLaTeX、LuaTeX-ja と日本語フォント、latexmk、AMS、mathtools、geometry、booktabs、hyperref、fix-cm を使用する。ルートで実行する。

```sh
latexmk -norc -r "$PWD/.latexmkrc"
python3 checks/verify.py
```

一稿だけ組む場合は latexmk の末尾に `"$PWD/papers/ca-plumbing.tex"` または `"$PWD/papers/higher-dilation.tex"` を付す。分割原稿は直接組版しない。LaTeX Workshop ではca-plumbing をワークスペースのルートとして開く。PDF と SyncTeX は build に出力する。生成 PDF は追跡しない。

同梱の [検算コード](checks/verify.py) は Python 3.9 以上の標準ライブラリを使う。入力はコード中で生成する。相異なる整数 0–5 からなる長さ 3–6 の順序付き配置について、局所二次形式を足して作った行列と、連続主小行列式・複比公式を有理数で比較する。さらに偶数の貼合せ係数による四枝の実現、五枝の補間障害、六次・八次巡回語の微分を検算する。

```text
configurations=1920 interval_minors=12720 cross_ratios=3960
A3_framings=190 five_branch_determinant=12 cyclic_derivatives=5 OK
```

## 確認の範囲

- 上記の有限検算を実行した。鎖の一般公式や Floer 理論、リンク群、巡回ホモロジーの証明の代用ではない。形式証明器は使用していない。
- 今回の実行環境に LuaTeX-ja と通常のフォント読込機構がなかったため、組版の点検は LuaLaTeX で article と Noto Serif CJK JP を使う一時的な互換クラスで実施した。正本のソースは標準の ltjsarticle を指定している。互換クラスは追跡しない。通常環境での改頁などは一致しないことがある。
- latexmk の両稿一括およびエディタ設定相当の個別コマンド、PDF、SyncTeX の出力、相互参照、引用、欠落字と紙面を確認した。標準 ltjsarticle 環境での再組版と VS Code の画面上の動作は未確認。
