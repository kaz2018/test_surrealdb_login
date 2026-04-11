# SurrealDB ログイン機能 プロトタイプ ドキュメント

## 1. 要件定義

### 目的
SurrealDB Cloud を使ったログイン機能の最小構成プロトタイプを作成し、動作を確認する。

### 要件
- SurrealDB Cloud の既存 namespace に新規データベースを作成して使用する
- ユーザーの新規登録（signup）とログイン（signin）ができること
- 認証成功時に JWT トークンが返却されること
- Python CLI と ブラウザ JS の2つのクライアントで動作確認を行う

### スコープ外
- パスワードリセット・変更
- ログアウト処理
- トークンの更新（refresh）
- フロントエンドのデザイン

---

## 2. ディレクトリ構成

```
.
├── .env.example          # 接続情報テンプレート（Python CLI用）
├── .gitignore
├── .claudeignore
├── DOCUMENT.md
├── python-cli/           # Python CLI クライアント
│   ├── main.py
│   ├── pyproject.toml
│   └── uv.lock
├── vanilla-js/           # ブラウザJS クライアント
│   ├── index.html
│   ├── config.js         # gitignore（実際の接続情報）
│   └── config.example.js # テンプレート
└── svelte/               # SvelteKit SPA クライアント
    ├── .env              # gitignore（実際の接続情報）
    ├── .env.example      # テンプレート
    ├── package.json
    ├── svelte.config.js
    ├── vite.config.js
    └── src/
        ├── app.html
        ├── lib/
        │   └── surreal.js  # DB接続ヘルパー
        └── routes/
            └── +page.svelte
```

---

## 4. 技術スタック

| 項目 | 内容 |
|------|------|
| データベース | SurrealDB Cloud |
| Python バージョン | 3.12 |
| パッケージ管理 | uv |
| Python SDK | surrealdb 1.0.8 |
| JS SDK (vanilla-js) | surrealdb 2.x (esm.sh CDN) |
| JS SDK (Svelte) | surrealdb ^1.0.0 (npm) |
| Svelte フレームワーク | SvelteKit 2.x + adapter-static (SPA モード) |
| Webサーバー (開発用) | Python 標準ライブラリ `http.server` / Vite dev server |

---

## 5. SurrealDB Cloud 接続情報

| 項目 | 値 |
|------|------|
| URL (WebSocket) | `wss://surreal-dragon-06emvh2un1o932cjgupvfh8eno.aws-aps1.surreal.cloud/rpc` |
| Namespace | `agemasu` |
| Database | `login_test` |

---

## 6. データベース設計

### テーブル: `user`

| フィールド | 型 | 備考 |
|-----------|-----|------|
| id | record | SurrealDB 自動生成 |
| email | string | メールアドレス形式バリデーションあり |
| password | string | argon2 ハッシュ済みで保存 |

### アクセス定義: `account`

レコードベース認証 (`TYPE RECORD`) を使用。パスワードのハッシュ化・JWT 発行は SurrealDB 側が担う。

---

## 7. セットアップ手順

### 5-1. SurrealDB スキーマ定義（Surrealist で一度だけ実行）

```sql
USE NS agemasu;
USE DB login_test;

DEFINE ACCESS account ON DATABASE TYPE RECORD
    SIGNUP ( CREATE user SET email = $email, password = crypto::argon2::generate($password) )
    SIGNIN ( SELECT * FROM user WHERE email = $email AND crypto::argon2::compare(password, $password) )
    WITH JWT ALGORITHM HS512 KEY 'change-this-to-a-long-random-secret';

DEFINE TABLE user SCHEMAFULL;
DEFINE FIELD email    ON user TYPE string ASSERT string::is_email($value);
DEFINE FIELD password ON user TYPE string;
```

> `DEFINE` 文が成功した場合、戻り値は `NONE` になる（正常）。

### 5-2. Python 環境構築

```bash
# リポジトリをクローン後
cd python-cli
cp ../.env.example ../.env  # ルートに .env を作成し実際の値を入力

# 依存パッケージのインストール（uv が自動で .venv を作成）
uv sync
```

### 5-3. .env の内容（ルートに配置）

```
SURREAL_URL=wss://YOUR_SURREAL_CLOUD_URL/rpc
SURREAL_NS=YOUR_NAMESPACE
SURREAL_DB=YOUR_DATABASE
```

### 5-4. ブラウザ JS の接続情報設定

`config.js` は gitignore されているため、`config.example.js` をコピーして作成する。

```bash
cd vanilla-js
cp config.example.js config.js
# config.js に実際の接続情報を入力
```

```javascript
// vanilla-js/config.js
export const SURREAL_URL = "wss://YOUR_SURREAL_CLOUD_URL/rpc";
export const SURREAL_NS  = "YOUR_NAMESPACE";
export const SURREAL_DB  = "YOUR_DATABASE";
```

### 5-5. Svelte の接続情報設定

`svelte/.env` は gitignore されているため、`.env.example` をコピーして作成する。

```bash
cd svelte
cp .env.example .env
# .env に実際の接続情報を入力
npm install
```

```
# svelte/.env
VITE_SURREAL_URL=wss://YOUR_SURREAL_CLOUD_URL/rpc
VITE_SURREAL_NS=YOUR_NAMESPACE
VITE_SURREAL_DB=YOUR_DATABASE
```

---

## 8. 使い方

### Python CLI

```bash
uv run python main.py
```

```
=== SurrealDB ログインテスト ===
1. 新規登録
2. ログイン
q. 終了

選択:
```

### ブラウザ (JS)

```bash
# ローカルサーバーを起動（ES modules は file:// では動作しないため必須）
uv run python -m http.server 8080
```

`http://localhost:8080` をブラウザで開く。

### Svelte SPA

```bash
cd svelte
cp .env.example .env  # 実際の接続情報を入力
npm install           # 初回のみ
npm run dev           # 開発サーバー起動 (http://localhost:5173)
```

本番ビルドの場合:

```bash
npm run build   # build/ ディレクトリに出力
npm run preview # ビルド結果をローカルで確認
```

---

## 9. 実装の要点

### Python SDK (surrealdb 1.0.8) のパラメータ形式

```python
# signup / signin 共通
db.signup({
    "access": "account",      # "ac" は不可
    "namespace": NS,          # "ns" は不可
    "database": DB,           # "db" は不可
    "variables": {            # ユーザー変数は必ず "variables" キーでラップ
        "email": email,
        "password": password,
    },
})
```

### JS SDK (surrealdb 2.x) のパラメータ形式

```javascript
// signup / signin 共通
await db.signup({
    namespace: NS,
    database: DB,
    access: "account",
    variables: { email, password },  // ユーザー変数は "variables" キーでラップ
});
```

---

## 10. トラブルシューティング

### T-1. `string::is::email` でエラーが出る

**原因:** SurrealDB 3.0 以降、関数名の書き方が変更された。

| バージョン | 書き方 |
|-----------|--------|
| 3.0 未満 | `string::is::email($value)` |
| 3.0 以降 | `string::is_email($value)` |

**対処:** `string::is_email($value)` に変更する。同様に `string::is::domain` → `string::is_domain` など `::is::` は全て `::is_` に統一されている。

---

### T-2. SSL 証明書エラー (macOS)

**エラー:**
```
ssl.SSLCertVerificationError: certificate verify failed: unable to get local issuer certificate
```

**原因:** python.org からインストールした Python は macOS のシステム証明書を使わないため。

**対処 (恒久的):**
```bash
open "/Applications/Python 3.12/Install Certificates.command"
```

**対処 (コードで回避):** `main.py` の先頭に追加

```python
import certifi
import os
os.environ['SSL_CERT_FILE'] = certifi.where()
```

---

### T-3. `'BlockingWsSurrealConnection' object does not support the asynchronous context manager protocol`

**原因:** surrealdb Python SDK 1.0.8 の `Surreal` クラスは同期（blocking）接続。`async with` / `await` は不要。

**対処:** `async with` → `with`、`await db.xxx()` → `db.xxx()` に変更し、`asyncio` を削除する。

---

### T-4. `KeyError: 'variables'`

**原因:** Python SDK 1.0.8 では、ユーザー定義の変数（email, password 等）を `variables` キーでラップする必要がある。

**誤り:**
```python
db.signup({"ac": "account", "email": email, "password": password})
```

**正しい:**
```python
db.signup({
    "access": "account",
    "namespace": NS,
    "database": DB,
    "variables": {"email": email, "password": password},
})
```

---

### T-5. `Expected string, got none`

**原因:** Python SDK のキー名が誤っている。`ac` / `ns` / `db` は受け付けない。

**正しいキー名:**

| 誤り | 正しい |
|------|--------|
| `"ac"` | `"access"` |
| `"ns"` | `"namespace"` |
| `"db"` | `"database"` |

---

### T-6. JS: `does not provide an export named 'default'`

**原因:** `esm.sh` 経由では default export が存在しない。

**誤り:**
```javascript
import Surreal from "https://esm.sh/surrealdb";
```

**正しい:**
```javascript
import { Surreal } from "https://esm.sh/surrealdb";
```

---

### T-7. JS: `The record access signup query failed`

**原因:** JS SDK にユーザー変数をフラットに渡すと SurrealDB に正しく届かない。

**対処:** `variables` キーでラップする。

```javascript
// 誤り
await db.signup({ namespace: NS, database: DB, access: "account", email, password });

// 正しい
await db.signup({ namespace: NS, database: DB, access: "account", variables: { email, password } });
```

---

### T-8. JS: `db.info is not a function`

**原因:** JS SDK v2 には `info()` メソッドが存在しない。

**対処:** `db.info()` の呼び出しを削除する。ログイン確認はトークンの取得をもって成功とする。

---

## 11. 動作確認結果

| クライアント | 新規登録 | ログイン |
|------------|---------|---------|
| Python CLI | ✅ | ✅ |
| ブラウザ JS | ✅ | ✅ |
| Svelte SPA | - | - |

ログイン成功時に JWT トークン（`eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9...`）が返却されることを確認済み。

---

## 12. ns:agemas / db:main に対するログインテスト（2026-04-11）

### 接続情報

| 項目 | 値 |
|------|------|
| URL | `wss://surreal-dragon-06emvh2un1o932cjgupvfh8eno.aws-aps1.surreal.cloud/rpc` |
| Namespace | `agemas` |
| Database | `main` |

### スキーマ構成

#### アクセス定義: `user`

```sql
DEFINE ACCESS user ON DATABASE TYPE RECORD
    SIGNIN (
        SELECT * FROM user
        WHERE user_id = $user_id
          AND crypto::argon2::compare(password, $password)
    )
    WITH JWT ALGORITHM HS512 ...
    DURATION FOR TOKEN 15m, FOR SESSION 1d
```

- `SIGNUP` なし → ユーザーは管理者が直接 `CREATE` で作成する
- 認証キーは `email` ではなく `user_id`

#### テーブル: `user`

| フィールド | 型 | デフォルト | 備考 |
|-----------|-----|-----------|------|
| user_id | string | なし | **必須**・UNIQUE インデックスあり |
| password | string | なし | **必須**・argon2 ハッシュ済みで保存 |
| first_name | string | なし | **必須** |
| last_name | string | なし | **必須** |
| role | string | `'user'` | `'admin'` を指定すると管理者権限 |
| created_at | datetime | `time::now()` | 自動設定 |

パーミッション:
- SELECT: `id = $auth.id` または `$auth.role = 'admin'` または未認証
- CREATE / DELETE: `$auth.role = 'admin'` のみ
- UPDATE: `id = $auth.id` または `$auth.role = 'admin'`

### テストユーザー作成（Surrealist で root 接続して実行）

```sql
USE NAMESPACE agemas;
USE DATABASE main;

CREATE user SET
    user_id    = 'testuser01',
    password   = crypto::argon2::generate('test_password_123'),
    first_name = 'Test',
    last_name  = 'User',
    role       = 'admin';
```

### Python CLI の変更点

`ns:agemasu / db:login_test` との差分:

| 項目 | 旧 (login_test) | 新 (main) |
|------|----------------|-----------|
| アクセス定義名 | `account` | `user` |
| 認証キー | `email` | `user_id` |
| SIGNUP | あり | なし |

`.env`:
```
SURREAL_NS=agemas
SURREAL_DB=main
```

`main.py` の signin 呼び出し:
```python
token = db.signin({
    "access": "user",
    "namespace": NS,
    "database": DB,
    "variables": {
        "user_id": user_id,
        "password": password,
    },
})
```

### 動作確認結果

| 操作 | 結果 |
|------|------|
| SIGNIN | ✅ 成功 |
| JWT トークン取得 | ✅ 成功（HS512、有効期限 15 分） |
| `db.info()` によるユーザー情報取得 | ✅ 成功 |

### 注意事項

`db.info()` のレスポンスに `password` ハッシュが含まれる。本番運用では以下のようにフィールドの SELECT パーミッションを制限することを推奨:

```sql
DEFINE FIELD password ON user TYPE string
    PERMISSIONS
        FOR select NONE
        FOR create, update FULL;
```
