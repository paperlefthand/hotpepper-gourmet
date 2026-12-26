# メンテナー向け手順書

管理者 (メンテナー) が行う作業の手順です. コントリビューター向けの手順は [CONTRIBUTING.md](CONTRIBUTING.md) を参照してください.

以降のコマンドは, リポジトリのルートで次の変数を設定してある前提です.

```bash
R=paperlefthand/hotpepper-gourmet
```

## 全体像

```text
Issue → ブランチ → PR (タイトル = Conventional Commits)
  → 必須チェック: ci-success (ci.yml) / pr-title (pr-title.yml) / verify-lockfile (verify-lockfile.yml)
  → Squash マージ (PR タイトルがコミットになり, 種類ラベルが自動で付く)
  → main への push: ci 成功後に TestPyPI へ開発版を公開 (publish-dev.yml)
  → vX.Y.Z タグの push: main 上か検証 → ci → PyPI 公開 → Sigstore 署名
    → GitHub Release (ノート自動生成) → ドキュメント更新 (publish.yml → docs.yml)

定期実行:
  - Dependabot: 依存関係と Actions の更新 PR (毎週)
  - integration.yml: 本番 API への統合テスト (毎週月曜 09:00 JST). 失敗すると api-change Issue を起票する
  - verify-lockfile.yml: actions.lock の検証 (毎週月曜 09:00 JST). 失敗すると GitHub からメールで通知される
```

| ワークフロー | 起動条件 | 役割 |
| --- | --- | --- |
| `ci.yml` | main 宛ての PR / main への push / publish.yml からの呼び出し | lint・format・型チェック・3.12〜3.14 のテスト |
| `pr-title.yml` | PR の作成・編集 | PR タイトルの検査と種類ラベルの付与 (fork からの PR は検査のみ) |
| `verify-lockfile.yml` | main 宛ての PR / main への push / 毎週月曜 / 手動 | `actions.lock` がワークフローと一致しているか, ロックしたコミットが参照先に実在するかの検証 |
| `publish-dev.yml` | main への push で ci が成功した後 | TestPyPI へ開発版 (`X.Y.Z.devN`) を公開. `X.Y.Z` は最新タグの PATCH を 1 つ上げたもの, `N` はこのワークフローの実行番号 |
| `publish.yml` | `v*` タグの push | PyPI 公開, 署名, GitHub Release, ドキュメント更新 |
| `docs.yml` | publish.yml からの呼び出し / 手動 | pdoc で生成したドキュメントを GitHub Pages へデプロイ |
| `integration.yml` | 毎週月曜 / 手動 | 本番 API に対する統合テスト |

## PR のレビューとマージ

1. 必須チェックの `ci-success`, `pr-title`, `verify-lockfile` が通っていることを確認します.
2. PR タイトルが変更内容を正しく表しているかを確認します. 必要なら, マージ前にメンテナーがタイトルを直接編集します (編集すると `pr-title` が再実行されます).
   - 公開 API (`Api` / `Option` / `Shop` / `SearchError`) の互換性を壊す変更なら, タイトルに `!` が付いているか (`breaking-change` ラベルが付いたか) を確認します.
3. ラベルを確認します. `feat` / `fix` / `docs` / `!` には自動でラベルが付きます. リリースノートでの分類を変えたい場合は手動で付け替えます.
   - fork からの PR にはラベルが自動で付きません (`GITHUB_TOKEN` が読み取り専用になるため). マージ前に手動で付けます.
4. **Squash and merge** でマージします. コミットメッセージは PR タイトルだけになります (PR の説明は入りません).

外部からの PR でも `ci.yml` は実行されます (fork からの PR は初回のみ, Actions タブで実行の承認が必要な場合があります). 統合テスト用の Secret は fork からの PR には渡りません.

## リリース手順

### 1. バージョンを決める

[SemVer](https://semver.org/lang/ja/) に従います. 1.0.0 までは次の規則とします.

| 前回のリリース以降の変更 | 上げる桁 | 例 |
| --- | --- | --- |
| 破壊的変更 (`breaking-change`) を含む | MINOR | 0.1.3 → 0.2.0 |
| 新機能 (`feat`) を含む | MINOR | 0.1.3 → 0.2.0 |
| バグ修正などのみ | PATCH | 0.1.3 → 0.1.4 |

未リリースの変更は次で確認できます.

```bash
git fetch --tags origin
git log --oneline "$(git describe --tags --abbrev=0 origin/main)"..origin/main
```

### 2. リリースノートをプレビューする

```bash
gh api "repos/$R/releases/generate-notes" -f tag_name=vX.Y.Z -f target_commitish=main --jq .body
```

分類がおかしい場合は, 該当する PR のラベルを付け替えます.

あわせて, PR タイトルからは読み取れない **利用者への影響** がないかを確認します. 代表的なのは, 実行時の依存ライブラリや Python バージョンの下限の変更です. 依存関係の更新 PR は「⬆️ 依存関係」にまとめられるため, 利用者の環境に影響することがノートから分かりません.

```bash
runtime_deps() {
  git show "$1:pyproject.toml" | uv run --no-project python -c '
import sys, tomllib
p = tomllib.load(sys.stdin.buffer)["project"]
print("requires-python", p.get("requires-python"))
print(*sorted(p.get("dependencies", [])), sep="\n")
for extra, deps in sorted(p.get("optional-dependencies", {}).items()):
    print(*(f"[{extra}] {d}" for d in sorted(deps)), sep="\n")
'
}
diff <(runtime_deps "$(git describe --tags --abbrev=0 origin/main)") <(runtime_deps origin/main)
```

`pyproject.toml` を TOML として読むため, 書式 (1 行か複数行か) に関係なく `[project]` の `requires-python`, `dependencies`, `optional-dependencies` だけを比べます. 開発用の `[dependency-groups]` は利用者に影響しないので対象外です. `<` が前回のリリース, `>` が main の値です. 出力があれば, 手順 5 でリリースノートに補足を追記します.

### 3. タグを push する

```bash
git switch main
git pull --ff-only
git tag -a vX.Y.Z -m "vX.Y.Z"
git push origin vX.Y.Z
```

- タグは `vMAJOR.MINOR.PATCH` 形式のみ有効です. それ以外の形式は `publish.yml` の `verify-tag` ジョブで止まります.
- パッケージのバージョンは, `publish.yml` がビルド前にタグから `uv version --frozen` で書き込みます. `pyproject.toml` の `version` はダミー値の `0.0.0` で固定しているため, リリース前にバージョンを上げる PR は不要です (ローカルの開発環境では常に `0.0.0` と表示されます).
- main に含まれないコミットにタグを付けると, `publish.yml` の `verify-tag` ジョブで止まります.

### 4. 公開を確認する

```bash
gh run watch "$(gh run list --workflow publish.yml --limit 1 --json databaseId --jq '.[0].databaseId')"
```

完了したら次を確認します.

- [PyPI](https://pypi.org/p/hotpepper-gourmet) に新バージョンが出ていること
- `uvx --refresh --from hotpepper-gourmet==X.Y.Z python -c "import pygourmet"` が成功すること
- [GitHub Releases](https://github.com/paperlefthand/hotpepper-gourmet/releases) にリリースノートと署名ファイルが添付されていること
- [ドキュメント](https://hotpepper-gourmet.miulabapp.com/) が更新されていること

### 5. リリースノートに補足を追記する

自動生成のノートには PR の一覧しか載りません. 手順 2 で利用者への影響が見つかった場合は, 公開後にノートの先頭へ補足を追記します. 署名ファイルなどの添付はそのまま残ります.

```bash
notes="$(mktemp)"
gh release view vX.Y.Z --json body --jq .body > "$notes"
"${EDITOR:-vi}" "$notes"  # 先頭に補足を書き足す (下の例を参照)
gh release edit vX.Y.Z --notes-file "$notes"
rm "$notes"
```

ノートは一時ファイルに書き出すため, 途中で中断してもリポジトリに残りません.

補足の例 (v0.0.6 で追記したもの):

```markdown
## ⚠️ 依存ライブラリの下限の引き上げ

このバージョンから, 実行時に必要な依存ライブラリの下限が上がりました. 古いバージョンを使っている環境では, 更新時にあわせてアップグレードされます.

| パッケージ | v0.0.5 | v0.0.6 |
| --- | --- | --- |
| httpx | `>=0.27.2` | `>=0.28.1` |
| pydantic | `>=2.9.2` | `>=2.12.5` |
```

ラベルの付け忘れで分類がずれていた場合も, 同じ手順でノートを直せます. あわせて PR にもラベルを付けておきます.

### 6. 失敗したとき

- **PyPI への公開前に失敗した場合** (verify-tag, ci, build): main で修正し, タグを付け直します.
  - build の `Check the version of the distributions` で失敗した場合は, タグから書き込んだバージョンが成果物に反映されていません. `pyproject.toml` の `version` が `dynamic` になっていないかなどを確認します.

  ```bash
  git push --delete origin vX.Y.Z
  git tag -d vX.Y.Z
  # 修正を main にマージした後, 手順 3 をやり直す
  ```

- **PyPI 公開後に失敗した場合** (署名, Release, ドキュメント): PyPI には同じバージョンを再アップロードできません. 該当ジョブを `gh run rerun <run-id> --failed` で再実行します. ドキュメントだけなら `gh workflow run docs.yml` でも再デプロイできます.
  - GitHub Release の公開後は, タグと添付ファイルを変更できません (「リポジトリの初期設定」の 11). Release を削除しても同じタグ名は再利用できないため, 作り直さずに次の PATCH を出します. リリースノートは公開後も編集できます.

- **公開したバージョンに重大な問題があった場合**: PyPI の管理画面 (Manage → Releases → Options → Yank) で yank し, 修正版を PATCH として出します. yank すると, バージョンを固定していない利用者にはインストールされなくなります.

## 週次統合テストが失敗したとき

`integration.yml` が失敗すると, 「週次統合テストが失敗しました」という Issue (`api-change` ラベル) が起票されます. Issue が open のまま再び失敗した場合は, その Issue にコメントが追記されます. 実行ログを開いて原因を切り分けます.

| 症状 | 原因 | 対応 |
| --- | --- | --- |
| タイムアウト, 5xx, 接続エラー | API 側の一時的な障害 | `gh workflow run integration.yml` で再実行し, 成功したら Issue を閉じる |
| `HOTPEPPER_KEYID is not set` / 認証エラー | Secret の未設定またはキーの無効化 | `integration` environment の Secret を更新する (後述) |
| Pydantic の `ValidationError` | レスポンスの仕様変更 (フィールドの追加・削除・型の変化) | 下記の手順で追従する |
| エラーメッセージの不一致 | API のエラーメッセージの変更 | テストの期待値を更新する |

仕様変更に追従する手順は次のとおりです.

1. [API リファレンス](https://webservice.recruit.co.jp/doc/hotpepper/reference.html) で変更点を確認し, Issue に記録します.
2. `src/pygourmet/shop.py` / `option.py` のモデルを修正し, 実レスポンスから API キーを除いたサンプルを `tests/data/` に追加して単体テストを書きます.
3. `fix(shop): ...` のような PR を出してマージし, PATCH リリースします.

## Dependabot の PR

毎週月曜 09:00 (JST) に, Python の依存関係 (`uv.lock` / `pyproject.toml`) と GitHub Actions の更新が, それぞれ 1 つの PR にまとめて届きます.

- PR タイトルは `chore(deps): ...` / `ci(deps): ...` 形式なので, そのまま `pr-title` を通過します.
- 公開から 3 日未満のバージョンは提案されません (`cooldown`). 公開直後のバージョンはサプライチェーン攻撃のリスクが高いためです. 次の 3 か所を同じ日数に揃えています. 揃っていないと, Dependabot が提案したバージョンを uv がロックできません.
  - `.github/dependabot.yml` の `cooldown.default-days`
  - `pyproject.toml` の `[tool.uv] exclude-newer`
  - `.github/workflows/ci.yml` の `UV_EXCLUDE_NEWER` (`uv tool install` には `pyproject.toml` の設定が適用されないため, 環境変数でも指定しています)
- CI が通れば Squash マージします. メジャーバージョンの更新を含む場合は, 変更履歴を確認してから判断します.
- GitHub Actions の更新 PR には, ワークフローの `uses:` に加えて `actions.lock` の差分が含まれます. 更新したアクションのコミットが変わっていること, 無関係なアクションのコミットが変わっていないことを確認します (下記「GitHub Actions のロックファイル」).
- `ruff` は `pyproject.toml` でバージョンを完全に固定しています. Dependabot がこの固定値を更新した PR では, フォーマット差分で CI が落ちることがあります. その場合はその PR のブランチで `uv run ruff format .` を実行し, コミットします.
- ビルドバックエンドの `uv_build` は, `pyproject.toml` の `[build-system]` で `>=0.X.Y,<0.(X+1)` のように上限を付けています. Dependabot がこの指定を更新するとは限らないため, uv_build の新しいマイナー版が出たら (公開から 3 日以上経ってから) 手動で上限を引き上げる PR (`build(deps): ...`) を出し, `uv build` の成果物に差がないことを確認します.

### セキュリティ更新

依存関係に既知の脆弱性が見つかると, Security タブの Dependabot alerts に通知が届き, 修正版へ更新する PR が週次の PR とは別に作成されます. 推移的依存 (httpx が使う certifi など) も対象です.

- セキュリティ更新には `cooldown` が適用されません. 修正版が出た時点で PR が作成されます.
- ただし `pyproject.toml` の `exclude-newer` は効くため, 修正版が公開から 3 日未満だと uv がロックできず, PR の作成に失敗することがあります. その場合は 3 日待つか, 急ぐときは次の手順で手動で取り込みます.
  1. `pyproject.toml` の `[tool.uv]` に `exclude-newer-package = { <パッケージ名> = false }` を追加します.
  2. `uv lock --upgrade-package <パッケージ名>` を実行し, `chore(deps): ...` の PR を出します.
  3. 修正版の公開から 3 日が過ぎたら, 追加した指定を削除して `uv lock` を実行する PR を出します. 3 日経つ前に削除すると, 元のバージョンに戻ります.

### ロックファイル全体の更新 (月次)

週次の PR が更新するのは, 主に `pyproject.toml` に書いた直接依存です. 推移的依存は, セキュリティ更新を除いて古いまま残ります. 月に 1 回を目安に, ロックファイル全体を手動で更新します.

```bash
uv lock --upgrade
uv sync
uv audit --frozen   # 既知の脆弱性がないことを確認する (experimental な機能のため警告が出ます)
uv run pytest
```

PR タイトルは `chore(deps): ロックファイル全体を更新する` とし, `dependencies` ラベルを付けます.

あわせて, gh-actions-lock 拡張の新しいバージョンが出ていないかを確認します. 拡張は Dependabot の対象外です. 更新の手順は下記「GitHub Actions のロックファイル」の注意点にあります.

```bash
gh api repos/github/gh-actions-lock/releases/latest --jq .tag_name
```

## GitHub Actions のロックファイル

ワークフローが使うアクションは, `.github/workflows/actions.lock` でコミットに固定しています. タグが別のコミットに付け替えられても, ロックしたコミットが実行されます. アクションが内部で呼び出すアクション (推移的依存) も対象です.

- ワークフローの `uses:` には `actions/checkout@v7.0.1` のような完全なバージョンタグを書きます. `@v7` のような指定は `gh actions-lock` が完全なタグに書き換えます. ブランチ名 (`@release/v1` など) は Dependabot が更新できないため使いません.
- `actions.lock` は手で編集しません. [gh-actions-lock](https://github.com/github/gh-actions-lock) で生成します.
- `verify-lockfile` (必須チェック) が, ロックファイルとワークフローのずれを検出します. ロックファイルが古いままマージすると, そのワークフローは起動時に失敗 (`startup_failure`) します.

### ワークフローの `uses:` を追加・変更したとき

```bash
gh extension install github/gh-actions-lock --pin v0.5.1   # 初回のみ
gh actions-lock            # actions.lock を更新する (@v7 のような指定は完全なタグに書き換わる)
gh actions-lock --verify   # CI と同じ検証
git add .github/workflows/
```

ワークフローと `actions.lock` は同じコミットに含めます. Dependabot の PR では, Dependabot が `actions.lock` も更新します. ただし新しく追加したワークフローは Dependabot がロックしないため, 追加時に上記を実行します.

`uv run prek install` 済みの環境では, `.github/workflows/` を変更したコミットで prek が `gh actions-lock --verify-local` を実行し, ロックし忘れを検出します. これはオフラインの検査で, ロックしたコミットが参照先に実在するかまでは確認しません. 拡張が入っていない環境ではスキップされます.

### `actions.lock` の差分の見方

- `commit` の変更は, ワークフローが実行するコードの変更です. 依存のバージョン更新と同じように, 更新先のリリース内容を確認します.
- `owner_id` / `repo_id` の変更は, 同じ名前のリポジトリが別のものに差し替わったことを意味します. めったに起きません. 理由が分かるまでマージしません.
- 更新していないアクションの行が変わっている場合も, 理由を確認します.

### 週次の検証が失敗したとき

リポジトリに変更がないのに `verify-lockfile` の定期実行が失敗した場合は, 参照先のリポジトリで何かが変わっています. Actions タブのログで, どのアクションが原因かを確認します.

1. 該当アクションのリポジトリで, タグやリリースの履歴を確認します. タグが付け替えられていないか, リポジトリが移管されていないかを見ます.
2. 正当な変更 (メンテナーによるタグの付け直しなど) と確認できたら, `gh actions-lock --relock` でロックファイルを作り直し, 差分を確認して PR を出します.
3. 理由が分からない場合は, そのアクションを使うワークフロー (特に `publish.yml`) を実行しません. タグの push によるリリースも控えます.

### 注意点

- `pypa/gh-action-pypi-publish` は実行時に Docker イメージを使います. コンテナイメージはロックの対象外です. `gh actions-lock` の `Cannot follow 2 workspace-local actions` という警告はこのためで, 対応は不要です.
- 拡張のバージョンを上げるときは, `verify-lockfile.yml` の `--pin` とこの手順の `--pin` を揃えます. 上げたあとに検証が失敗する場合は, `gh actions-lock --relock` でロックファイルを作り直し, 差分を確認します.
- `gh actions-lock --accept-moved` は, ロックしたコミットが参照先から消えた場合にそれを受け入れるオプションです. 理由 (タグの付け替えなど) を確認するまで使いません.

## AI エージェント向けの指示書

`AGENTS.md` (ルート / `src/` / `tests/`) と `.claude/` はコードと一緒に古くなります. 次のときに見直します.

- 公開 API, 例外, ディレクトリ構成, 開発コマンドを変えたとき (同じ PR で更新します)
- リリースの前

見直しには Claude Code の `/doctor prompt-audit` (v2.1.283 以降) が使えます. 古くなった指示, 存在しないファイルやコマンドへの参照, ファイル間の矛盾を一覧にし, 修正案を出します (ファイルは変更しません).

追加・削除の判断基準は「AI を使わない貢献者にも同じことを求めるか」です. 求めるなら AGENTS.md と CI に書き, 求めないならメンテナー個人の設定 (`~/.claude/` など) に置きます. エージェントへの作業プロンプトや好みの進め方など, メンテナー個人のワークフローはリポジトリに含めません.

## ラベル

| ラベル | 付与 | 用途 |
| --- | --- | --- |
| `breaking-change` | 自動 (タイトルの `!`) / 手動 | リリースノートの「💥 破壊的変更」 |
| `enhancement` | 自動 (`feat`) / Issue テンプレート | 「✨ 新機能」 |
| `bug` | 自動 (`fix`) / Issue テンプレート | 「🐛 バグ修正」 |
| `documentation` | 自動 (`docs`) | 「📝 ドキュメント」 |
| `dependencies` | Dependabot | 「⬆️ 依存関係」 |
| `api-change` | 統合テストの失敗 / Issue テンプレート | 公式 API の仕様変更への追従 |
| `good first issue` / `help wanted` | 手動 | 外部の方に取り組んでほしい Issue |

## リポジトリの初期設定

リポジトリを GitHub Flow に移行したときに行った設定です. 設定を作り直す場合にも使います.

### 1. マージ方式

Squash マージのみを許可し, PR タイトルをコミットメッセージにします. PR の説明は含めません. Dependabot の PR の説明には更新先のリリースノートが引用され, その中に `[skip ci]` があると main の CI や公開のワークフローが起動しなくなるためです.

```bash
gh api -X PATCH "repos/$R" \
  -F allow_squash_merge=true -F allow_merge_commit=false -F allow_rebase_merge=false \
  -f squash_merge_commit_title=PR_TITLE -f squash_merge_commit_message=BLANK \
  -F delete_branch_on_merge=true
```

### 2. main ブランチのルールセット

クラシックなブランチ保護を削除し, ルールセットに置き換えます. 内容は次のとおりです.

- PR を必須にする (承認数 0, Squash のみ)
- 必須チェックは `ci-success`, `pr-title`, `verify-lockfile`
- force push と削除を禁止する
- 管理者は PR 経由でのみバイパスできる (`actor_id: 5` は Admin ロール)

```bash
gh api -X DELETE "repos/$R/branches/main/protection"
gh api -X POST "repos/$R/rulesets" --input - <<'EOF'
{
  "name": "main",
  "target": "branch",
  "enforcement": "active",
  "conditions": { "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] } },
  "bypass_actors": [
    { "actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "pull_request" }
  ],
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": 0,
        "dismiss_stale_reviews_on_push": false,
        "require_code_owner_review": false,
        "require_last_push_approval": false,
        "required_review_thread_resolution": false,
        "allowed_merge_methods": ["squash"]
      }
    },
    {
      "type": "required_status_checks",
      "parameters": {
        "strict_required_status_checks_policy": false,
        "required_status_checks": [
          { "context": "ci-success" },
          { "context": "pr-title" },
          { "context": "verify-lockfile" }
        ]
      }
    }
  ]
}
EOF
```

### 3. リリースタグのルールセット

`v*` タグの作成・更新・削除を管理者だけに許可します.

```bash
gh api -X POST "repos/$R/rulesets" --input - <<'EOF'
{
  "name": "release-tags",
  "target": "tag",
  "enforcement": "active",
  "conditions": { "ref_name": { "include": ["refs/tags/v*"], "exclude": [] } },
  "bypass_actors": [
    { "actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always" }
  ],
  "rules": [{ "type": "creation" }, { "type": "update" }, { "type": "deletion" }]
}
EOF
```

### 4. 脆弱性の非公開報告

```bash
gh api -X PUT "repos/$R/private-vulnerability-reporting"
```

### 5. ラベル

```bash
gh label create breaking-change --color B60205 --description "公開 API の互換性を壊す変更"
gh label create api-change --color FBCA04 --description "公式 API の仕様変更への追従"
```

### 6. Environment

ワークフローの environment ごとに, デプロイできるブランチやタグを制限します.

```bash
# integration / testpypi: main からのみ
for env in integration testpypi; do
  gh api -X PUT "repos/$R/environments/$env" --input - <<'EOF'
{ "deployment_branch_policy": { "protected_branches": false, "custom_branch_policies": true } }
EOF
  gh api -X POST "repos/$R/environments/$env/deployment-branch-policies" -f name=main -f type=branch
done

# pypi: v* タグからのみ
gh api -X PUT "repos/$R/environments/pypi" --input - <<'EOF'
{ "deployment_branch_policy": { "protected_branches": false, "custom_branch_policies": true } }
EOF
gh api -X POST "repos/$R/environments/pypi/deployment-branch-policies" -f name='v*' -f type=tag

# github-pages: 既存の main に加えて, リリース時のデプロイ用に v* タグを許可する
gh api -X POST "repos/$R/environments/github-pages/deployment-branch-policies" -f name='v*' -f type=tag
```

統合テスト用の API キーは, メンテナー自身が Secret に登録します. 値は対話的に入力します.

```bash
gh secret set HOTPEPPER_KEYID --env integration --repo "$R"
```

### 7. PyPI / TestPyPI の Trusted Publisher

PyPI と TestPyPI の管理画面 (Your projects → Manage → Publishing) で, 次の設定が登録されていることを確認します.

| 公開先 | Workflow | Environment |
| --- | --- | --- |
| PyPI | `publish.yml` | `pypi` |
| TestPyPI | `publish-dev.yml` | `testpypi` |

### 8. セキュリティ機能と Actions の既定権限

Dependabot alerts とセキュリティ更新, Secret scanning と push protection を有効にします.

```bash
gh api -X PUT "repos/$R/vulnerability-alerts"
gh api -X PUT "repos/$R/automated-security-fixes"
gh api -X PATCH "repos/$R" --input - <<'EOF'
{
  "security_and_analysis": {
    "secret_scanning": { "status": "enabled" },
    "secret_scanning_push_protection": { "status": "enabled" }
  }
}
EOF
```

`GITHUB_TOKEN` の既定権限を読み取りのみにし, Actions による PR の承認を禁止します. 書き込みが必要なジョブは, 各ワークフローの `permissions` で個別に指定しています.

```bash
gh api -X PUT "repos/$R/actions/permissions/workflow" \
  -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
```

### 9. Require lockfile ポリシー

`actions.lock` に載っていないワークフローを, GitHub 側で起動時にブロックするポリシーです. `verify-lockfile` は PR 自身がワークフローを書き換えられますが, このポリシーはリポジトリ設定なので書き換えられません. 2026-11-16 に有効にしました (ポリシー名 `require actions.lock`).

作成は画面から行います. 試行用の Evaluate は GitHub Enterprise Cloud でしか使えないため, 最初から Active にします.

1. Settings → Actions → Policies → New policy を開きます.
2. Require lockfile にチェックを入れ, Enforcement status を Active, 対象を全ワークフローにします.
3. 有効にした直後に, `ci` / `pr-title` / `verify-lockfile` / `publish-dev` / `integration` / `website` と CodeQL が実行できることを確認します. ブロックされたワークフローは `startup_failure` になり, PR のチェック一覧には出ません. Actions タブで確認します.
4. 実行できないものがあれば, ポリシーを無効に戻して原因を調べます.

設定内容は API で確認できます.

```bash
gh api "repos/$R/actions/policies" --jq '.policies[] | {name, enforcement}'
```

このポリシーが有効なため, **新しいワークフローを追加するときは, 必ず `gh actions-lock` でロックしてからマージします.** ロックしていないワークフローは, `uses:` が 1 つもなくても起動できません.

なお, ワークフローにコミット SHA を直接書く必要はありません. ロックファイルがその役割を担うため, 「Require actions to be pinned to a full-length commit SHA」の設定も使っていません.

### 10. ドキュメントの公開先

ドキュメントは <https://hotpepper-gourmet.miulabapp.com/> で公開します. 設定は次の順で行います.

1. このリポジトリの Settings → Pages の Custom domain に `hotpepper-gourmet.miulabapp.com` を入力し, 保存します.

2. miulabapp.com の DNS (Cloudflare) に, 次のレコードを追加します.

   | Type | Name | Content | Proxy status |
   | --- | --- | --- | --- |
   | CNAME | `hotpepper-gourmet` | `paperlefthand.github.io` | DNS only |

3. 証明書が発行されたら, Settings → Pages の Enforce HTTPS を有効にします. 選べるようになるまで, 最大 24 時間かかることがあります.

4. リポジトリの Website 欄を同じ URL にします.

   ```bash
   gh repo edit "$R" --homepage https://hotpepper-gourmet.miulabapp.com/
   ```

GitHub Actions から公開しているため, [`CNAME` ファイルは不要です](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site) (置いても無視されます). `docs.yml` にも, ドメインのための設定は要りません.

### 11. Immutable releases

公開した GitHub Release のタグと添付ファイルを, 後から変更・削除できないようにします. 有効にする前に公開した Release には適用されません.

```bash
gh api -X PUT "repos/$R/immutable-releases"
gh api "repos/$R/immutable-releases" --jq .enabled   # 確認
```

公開後はファイルを添付できないため, `publish.yml` では `gh release create` に配布物と署名をまとめて渡します. `gh` は下書きを作成し, すべて添付してから公開します.

### 12. その他 (任意)

トピックを設定し, 使っていない Wiki を無効にします.

```bash
gh repo edit "$R" \
  --add-topic hotpepper,api-client,python,pydantic,httpx \
  --enable-wiki=false
```

## GitHub Flow への移行 (初回のみ)

以前は `dev` ブランチを経由していました. 移行は次の順で行いました.

1. 移行用ブランチ (`dev` と `main` の履歴を統合済み) から `main` 宛ての PR を作成し, CI が通ることを確認します.

2. `dev` 由来のコミット履歴を残すため, この PR だけは **Create a merge commit** でマージします. 「リポジトリの初期設定」の 1, 2 はこのマージの後で適用します.

3. 「リポジトリの初期設定」の 1〜6 を適用し, Secret を登録します.

4. `gh workflow run integration.yml` と `gh workflow run docs.yml` を実行し, 成功することを確認します.

5. `dev` ブランチを削除します.

   ```bash
   git push origin --delete dev
   git branch -D dev
   ```
