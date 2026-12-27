# [![3D Agent Skills](media/banner.webp)](media/)

[中文](README.md) · [English](README.en.md) · 日本語 · [資料](docs/README.md) · [リリース](https://github.com/Boulea7/3d-agent-skills/releases) · [MIT](LICENSE)

Codex、Claude Code、Antigravity、VS Code Copilot で使える、独立した 2 つの 3D スキルです。

**[brief-3d](skills/brief-3d/SKILL.md)**　雨上がりの海辺の信号所を Blender で作るための指示を書いてください。橋のたもと、手すりのそば、入口の内側で何を見せるか決めてください。

**[build-3d](skills/build-3d/SKILL.md)**　その指示に沿って編集可能なシーンを作ってください。遠くからでも屋根のホーンが分かり、近づくと丸めた縁に空の光が映るように。軽量化後も同じ構図で確認してください。

## インストール

```sh
git clone https://github.com/Boulea7/3d-agent-skills.git
cd 3d-agent-skills
python3 install.py codex
python3 install.py codex --check
```

[軽量版 ZIP](https://github.com/Boulea7/3d-agent-skills/releases/latest/download/3d-agent-skills-lite.zip) を展開したフォルダーで、最後の 2 行だけ実行しても導入できます。`codex` の代わりに `claude`、`antigravity`、`copilot`、`all` も指定できます。[プロジェクトへの導入と更新](docs/install.md)

## ホーンの縁は何分割？

| 遠景 · 32 分割 | 近景 · 64 分割 |
| :---: | :---: |
| ![屋根の上のアンテナとホーン](examples/signal/far-32.webp) | ![真鍮の縁、さび、赤い金具](examples/signal/near-64.webp) |

どちらも Blender でレンダリングした画像です。近景でもホーンの円周を [32 分割](examples/signal/near-32.webp)にすると、縁の誤差は 0.32 から 1.28 ピクセルに増えます。[オフライン版をダウンロード](https://github.com/Boulea7/3d-agent-skills/releases/latest/download/signal-station.html)すると、距離、バンプ、粗さ、照明を切り替えて比較できます。[再現手順](examples/signal/)

- **画づくり**　[絵コンテから負荷の計測まで](docs/workshop/quality.md) · [照明の比較](examples/radio/) · [プロンプト集](docs/prompt-cards.md)
- **出典**　[元動画の検証](docs/video.md) · [モデルと論文](docs/research/models.md) · [コミュニティ](docs/research/community.md)
- **評価**　[複数課題の比較](docs/cross-task-evaluation.md) · [公開記録 5 件](docs/research/real-runs.md) · [ローカル検証](CONTRIBUTING.md)

公開記録は 1 課題分で、編集用ファイルは未検証です。複数課題の集計例には模擬データを使っています。資料の多くは中国語です。
