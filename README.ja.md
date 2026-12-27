# 3D Agent Skills

[中文](README.md) · [English](README.en.md) · 日本語　|　[導入ガイド](docs/install.md) · [資料一覧](docs/README.md) · [リリース](https://github.com/Boulea7/3d-agent-skills/releases) · [MIT](LICENSE)

Codex、Claude Code、Antigravity 向けの 2 つのスキルです。アイデアを制作指示にまとめ、編集可能な 3D シーンを作り、書き出したデータを検証します。片方だけでも使えます。

| 均一な環境光 | 暖色と寒色のライトを使った照明 |
| :---: | :---: |
| ![白い環境光で照らした港のラジオ](examples/radio/10.png) | ![同じラジオの取っ手と濡れた石に映る光](examples/radio/11.png) |

取っ手の縁と濡れた石の反射に注目してください。形状、材質、カメラ、露出を固定し、照明だけを変えています。[Blender で再現する](examples/radio/) · [背面を見る](examples/radio/rear.png)

ソースをダウンロードし、`examples/radio/index.html` を開くと、スライダーで比較できます。

## インストール

```sh
git clone https://github.com/Boulea7/3d-agent-skills.git
cd 3d-agent-skills
python3 install.py codex --dry-run
python3 install.py codex
python3 install.py codex --check
```

`codex` の代わりに `claude`、`antigravity`、`all` を指定できます。プロジェクトを限定するには `--project /path/to/project`、片方だけなら `--skill build-3d` を追加します。

導入には Python 3 の標準ライブラリだけを使います。同名のスキルと内容が異なる場合は書き込み前に停止します。作例の再現には Blender 5.x が必要です。[更新手順](docs/install.md)

## 試してみる

**[brief-3d](skills/brief-3d/SKILL.md) · プロンプトの作成**

> 「雨上がりの港に置かれたラジオ」を Blender 用の制作指示にまとめてください。オレンジ色の取っ手は残し、寸法の仮定を明記してください。各工程に確認方法と修正案を添え、プロンプトだけを返してください。

**[build-3d](skills/build-3d/SKILL.md) · 制作、修正、レビュー**

> 指示に沿ってラジオを作ってください。側面から取っ手の隙間を測り、背面の継ぎ目を確認してください。編集可能なファイルを開き直し、測定値と根拠、未確認の項目を報告してください。

## 目的別ガイド

| 目的 | 参考資料 |
| --- | --- |
| 違和感の原因を探る | [プロンプト集](docs/prompt-cards.md) · [診断表](skills/build-3d/references/diagnosis.md) · [Blender の失敗例 8 件](examples/blender-failures/) |
| 材質や書き出しを確認する | [ホーローの表札](examples/enamel/) · [焦点距離の比較](examples/calibration/) · [GLB の再読み込み](examples/export-audit/) |
| モデルを比較する | [タスク別レポート](docs/cross-task-evaluation.md) · [卓上ランプ](examples/blender-tasks/desk-lamp/) · [カメラと照明](examples/blender-tasks/camera-lighting/) |
| 出典をたどる | [動画の検証](docs/video.md) · [論文と評価](docs/research/models.md) · [公開実行記録 5 件](docs/research/real-runs-report.md) |

公開記録は 1 課題分で、編集用ファイルは未検証です。複数課題の集計例には模擬データを使っています。調査資料の多くは中国語です。[ローカル検証と貢献方法](CONTRIBUTING.md)
