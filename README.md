# transcript-db

トランスクリプト分析に必要な仮想的なDBを作成する。

## ビルド方法

1. `.env` の作成

    `.env.sample` をコピーして、環境設定ファイルを作成する

2. MongoDB サーバーを起動する

    ```bash
    docker compose up -d
    ```

3. DB にデータを挿入する

    ```bash
    uv run scripts/create_db.py
    ```

4. チェック

    ```bash
    docker exec mongodb mongosh -u root -p password --quiet --eval '
    db = db.getSiblingDB("lsegkd");
    print("headlines:", db.headlines.countDocuments({}));
    print("transcripts:", db.transcripts.countDocuments({}));
    print("securities:", db.securities.countDocuments({}));
    '
    ```

5. (Optional) インデックスを作成する

    ```bash
    uv run scripts/create_index.py
    ```

## データ取得

### event_id でイベントを取得

```bash
# headline と transcript の両方を取得
uv run scripts/get_event.py <event_id>

# headline のみ
uv run scripts/get_event.py <event_id> --headline-only

# transcript のみ
uv run scripts/get_event.py <event_id> --transcript-only
```

### RIC で securities を検索

```bash
uv run scripts/get_security.py <RIC>
```

## その他のコマンド

```bash
# インデックス一覧を表示
uv run scripts/create_index.py --show
```
