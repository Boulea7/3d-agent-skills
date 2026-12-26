# 3D Agent Skills

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [インストール](docs/install.md) · [評価手順](docs/evaluation.md)

Codex、Claude Code、Antigravity などの Agent が、きれいな一枚絵だけでなく、再開・編集・検証できる 3D 工程を納品するための短いワークフローです。

## 内容

- `skills/brief-3d` はアイデアを実行可能な Blender タスクに整理します
- `skills/build-3d` は形状、材質、照明、カメラ、スタイル、書き出しを検証します
- `docs/` には研究、失敗診断、ワークショップ、評価手順があります
- `examples/` には Blender スクリプト、検査器、GLB、失敗サンプルがあります

Skill 本体は短く、詳細は必要なときだけ `references/` から読みます。

## インストール

```sh
python3 install.py all
python3 install.py all --check
```

異なるファイルがすでにある場合、インストーラーは停止して元のファイルを残します。差分を確認してから `--upgrade` を使ってください。

```sh
python3 install.py codex --skill build-3d
python3 install.py claude --skill brief-3d
python3 install.py antigravity
```

## 最短プロンプト

```text
brief-3d を使い、「雨上がりの港のラジオ」を Blender Agent 用のタスクに整理してください。用途、観察者、単位、寸法、固定項目、未知項目、段階的な検査、視覚ツールがない場合の測定方法を明記してください。
```

```text
build-3d を使ってこのラジオを読み取り専用で検証してください。正面、側面、底面、構図外の視点を確認し、浮き、交差、隙間、反射、白飛びの証拠を報告してください。影響が最大の問題を一つだけ修正し、ファイルを再開して検証してください。
```

## 六つの原則

1. 用途、観察者、尺度、向き、納品物、不変条件を先に固定する
2. シルエット、負の空間、接触、隙間、第二の視点を先に確認する
3. 細部には製造または使用上の理由を持たせ、表面が変わる場所だけ法線、粗さ、金属度を変える
4. ベースラインを保存し、一度に一つの変数だけを変更する
5. 納品寸法、構図外の視点、ファイル再開、対象ツールへの再インポートを確認する
6. 観察、仮説、設計判断、未検証項目を分けて記録する

## 入口

- [動画の逐段分析](docs/video.md)
- [失敗診断](docs/diagnosis.md)
- [再現可能な評価](docs/evaluation.md)
- [失敗サンプルと証拠マトリクス](docs/research/evidence-matrix.md)
- [中国語と英語のプロンプトカード](docs/prompt-cards.md)
- [モデル、論文、コミュニティの証拠](docs/research/benchpapers.md)
- [多モデル比較評価](docs/multimodel-evaluation.md)
- [実公開ランと証拠の境界](docs/research/real-runs.md)
- [タスク横断・モデル横断レポート](docs/cross-task-evaluation.md)

## 再現可能なサンプル

- [`examples/radio`](examples/radio) 雨上がりの港のラジオ
- [`examples/enamel`](examples/enamel) 剥がれた青いエナメル看板
- [`examples/calibration`](examples/calibration) 焦点距離、カメラ移動、sRGB の検証
- [`examples/failures`](examples/failures) Blender 不要の決定的な失敗サンプル
- [`examples/export-audit`](examples/export-audit) クリーンプロセスでの GLB 再読込検査
- [`examples/evaluation`](examples/evaluation) 六つの評価カードの失敗記録
- [`examples/blender-failures`](examples/blender-failures) Blender 5.x で再現できる八つの失敗と修復経路
- [`examples/blender-tasks/desk-lamp`](examples/blender-tasks/desk-lamp) 編集、PBR、照明、GLB 再読込を再現できるタスク
- [`examples/blender-tasks/camera-lighting`](examples/blender-tasks/camera-lighting) 複数カメラ、暖色・寒色照明、GLB 再読込のタスク

サンプルは検証用であり、製造認証や安全認証ではありません。外部資料、Bilibili の動画、完全な逐語転写、認証情報は含みません。

## ライセンスと貢献

オリジナルのコード、Skill、ドキュメント、サンプルは MIT です。再現可能なタスク、入力制限、バージョン、検証コマンド、失敗例、証拠リンクを歓迎します。詳細は [`CONTRIBUTING.md`](CONTRIBUTING.md) を参照してください。

現在の公開版は `v0.5.0` です。
