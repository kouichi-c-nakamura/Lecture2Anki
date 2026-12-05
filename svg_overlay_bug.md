# Anki SVGオーバーレイ調査メモ（Lecture2Anki）

## 1. 根本原因：Anki内蔵 `reviewer.css` の `max-height: 95vh`
- 外部HTML（`temp.html`）やカード共通CSS・ExpandedHTMLを単体で試しただけでは画像が潰れず、DevToolsのComputed確認でAnkiレビュー画面内蔵の `reviewer.css`（`img { max-width: 100%; max-height: 95vh; }`）が高さ上限を課していたことが判明した。
- 横幅が固定・制限される縦長画像（例：`759 × 1099`）では、`height: auto` よりも `max-height: 95vh` が優先され、上下方向が圧縮される。
- **対策：** 対象 `<img>` に `max-height: none !important;`（あわせて `width: 100% !important; height: auto !important; max-width: 100% !important;`）を明示し、Ankiの `max-height: 95vh` 制限を解除する。

## 2. 縦横比と `viewBox` 高さ $H$ の一致
- 縦長・横長・変則比率の画像ごとに、実寸（幅 $W$ × 高さ $H_{\text{px}}$）から $H = \text{round}(1000 \times H_{\text{px}} / W)$ を算出し、`viewBox="0 0 1000 H"` に設定する（`preserveAspectRatio="none"` は使用しない）。
- `759 × 1099`（縦長）の場合は $H = \text{round}(1000 \times 1099 / 759) = 1448$ となり、`viewBox="0 0 1000 1448"` が対応する。

## 3. 座標計算とラベル・UIの安定化
- LLMの目測座標は粗さが出るため、対象構造の割合（`X%`, `Y%`）と `H` の掛け算コメントを各図形直前に明記し、微調整時は既存座標を基準に動かす。
- 複数SVG表示時のスタイル競合・消失を防ぐため、SVG内に `<defs>` や `<style>` を置かず、各 `<text>` にフォント指定と黒縁取り（`paint-order: stroke; stroke: #000000; stroke-width: 4.5px;`）をインライン記述する。
- `Toggle` ボタンは親要素基準（`this.parentElement.querySelector('svg')`）で `<svg>` を切り替えるようにして要素順の変化に強くする。