# Workspace Rules

## 重要規則（制約事項）

- **C ドライブ直下への勝手なディレクトリ作成の禁止**:
  ユーザーからの明示的な指示がない限り、C ドライブ直下（`C:\`）やルートディレクトリに勝手に新規ディレクトリやファイルを作成してはいけません。
- **ファイル配置場所の厳守**:
  作業用ファイルや一時ファイルは、ユーザーが指定したパス（`C:\Temp`）または本ワークスペース内のみに配置してください。

## 開発・実行ルール (uv 必須)

- **Python パッケージマネージャー**:
  - 本プロジェクトでは **`uv` の使用が必須** です。
  - スクリプト実行は `uv run 01_build_fonts.py` で行います。
  - 依存関係の同期は `uv sync --locked --group dev` で行います。
- **静的解析（超厳格ゲート）**:
  - 初期セットアップは `uv sync --locked --group dev` と `npm ci` で行います。
  - 全チェックは `pre-commit run --all-files` で実行します。
  - 個別チェックは以下のコマンドで実行します。
  - `uv run ruff check .` と `uv run ruff format --check .` を実行します。
  - `uv run mypy` と `uv run pyright --warnings` を実行します。
  - `uv run bandit -c pyproject.toml -r .` を実行します。
  - `uvx --from semgrep==1.190.0 semgrep scan --error --config p/python --config p/secrets .` を実行します。
  - `SKIP=` や `--no-verify` は使用禁止です。
- **抑制コメントの禁止**:
  - noqa、type ignore、eslint-disable などの抑制コメントは禁止です。根本原因を修正してください。
  - 抑制コメントの検出は `scripts/check_suppression_comments.py` が行います。
- **PR レビュー**:
  - PR 作成後は GitHub Actions の Static Analysis ワークフローが全フックを実行します。green になるまで修正してください。
  - 追加レビューが必要な場合は PR に `/request-review` とコメントします。
