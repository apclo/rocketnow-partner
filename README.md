# 日本全国飲食店舗リスト自動収集ツール

Uber Eatsから日本全国の飲食店舗情報を自動収集し、Google Places APIで補完するツールです。

## 機能

- **全国対応**: 47都道府県の主要都市から店舗情報を収集
- **BrightDataプロキシ**: 安定したデータ取得
- **Google Places API連携**: 電話番号・ウェブサイト・住所情報を自動補完
- **チェーン店舗除外**: コンビニ・ファストフード・居酒屋チェーンなどを自動判定・除外
- **多形式出力**: CSV（Excel互換）、JSON、SQLite、Markdownレポート

## セットアップ

### 1. 依存パッケージのインストール

```bash
pip install -r requirements.txt
```

### 2. 環境変数の設定

`.env.example`を`.env`にコピーし、必要な情報を設定してください。

```bash
cp .env.example .env
```

`.env`ファイルに以下を設定:

```env
# BrightData Proxy Settings
BRIGHTDATA_USERNAME=your_username
BRIGHTDATA_PASSWORD=your_password
BRIGHTDATA_ENDPOINT=zproxy.lum-superproxy.io:22225

# Google Places API
GOOGLE_PLACES_API_KEY=your_api_key_here

# Output Settings
OUTPUT_DIR=out
```

### 3. ChromeDriverのインストール

Seleniumを使用するため、ChromeDriverが必要です。

```bash
# macOSの場合
brew install chromedriver

# または、手動でダウンロード
# https://chromedriver.chromium.org/downloads
```

## 使用方法

### 基本的な実行

```bash
python main.py
```

### 実行結果

`out/`ディレクトリに以下のファイルが生成されます:

- `restaurants.csv` - 営業向けリスト（Excel互換、BOM付きUTF-8）
- `営業リスト.csv` - 社内営業資料向けCSV
- `restaurants.json` - プログラム連携用JSON
- `restaurants.db` - SQLiteデータベース
- `report.md` - 実行レポート（照合率・コール数など）
- `excluded_stores.json` - 除外されたチェーン店舗の記録
- `all_stores_list.json` - 取得直後の全店舗ID一覧

## 除外されるチェーン店舗

以下のカテゴリのチェーン店舗が自動的に除外されます:

- **コンビニ**: セブンイレブン、ローソン、ファミリーマートなど
- **ファストフード**: マクドナルド、すき家、吉野家、松屋など
- **居酒屋チェーン**: 白木屋、魚民、和民、鳥貴族など
- **その他**: スターバックス、ココス、ガスト、サイゼリヤなど

除外リストは`config.py`の`CHAIN_STORE_PATTERNS`で管理されています。

## コスト試算

### Google Places API

- Text Search: 無料枠内（月間$200相当まで）
- Place Details: 無料枠内（月間$200相当まで）

### BrightData

- Web Unlocker: $1.5 / 1,000成功リクエスト
- 全国収集の場合、約$5-10程度を想定

## プロジェクト構造

```
.
├── main.py              # メイン実行スクリプト
├── config.py            # 設定ファイル
├── scraper.py           # Uber Eatsスクレイパー
├── places_api.py        # Google Places API連携
├── chain_detector.py    # チェーン店舗判定
├── data_normalizer.py   # データ正規化
├── output_writer.py     # 出力処理
├── requirements.txt     # 依存パッケージ
├── .env.example         # 環境変数テンプレート
└── README.md            # このファイル
```

## 注意事項

1. **レート制限**: Google Places APIにはレート制限があります。大量のデータを取得する場合は適切な間隔を設けてください。

2. **BrightDataプロキシ**: プロキシの認証情報は安全に管理してください。

3. **ChromeDriver**: ChromeDriverのバージョンはChromeブラウザのバージョンと一致させる必要があります。

4. **データの正確性**: 取得したデータは必ず確認してください。店舗情報は変更される可能性があります。

## ライセンス

このプロジェクトは内部使用を想定しています。

## 更新履歴

- 2025-01-XX: 初版リリース（全国対応版）

