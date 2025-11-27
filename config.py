"""設定ファイル"""
import os
from dotenv import load_dotenv

load_dotenv()

# BrightData Proxy設定
BRIGHTDATA_USERNAME = os.getenv("BRIGHTDATA_USERNAME", "")
BRIGHTDATA_PASSWORD = os.getenv("BRIGHTDATA_PASSWORD", "")
BRIGHTDATA_ENDPOINT = os.getenv("BRIGHTDATA_ENDPOINT", "zproxy.lum-superproxy.io:22225")

# Google Places API設定
GOOGLE_PLACES_API_KEY = os.getenv("GOOGLE_PLACES_API_KEY", "")

# 出力ディレクトリ
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "out")

# Uber Eats設定
UBER_EATS_BASE_URL = "https://www.ubereats.com/jp"

# 日本全国の主要都市リスト（都道府県庁所在地 + 主要都市）
JAPANESE_CITIES = [
    "札幌", "青森", "盛岡", "仙台", "秋田", "山形", "福島",
    "水戸", "宇都宮", "前橋", "さいたま", "千葉", "東京", "横浜",
    "新潟", "富山", "金沢", "福井", "甲府", "長野", "岐阜",
    "静岡", "名古屋", "津", "大津", "京都", "大阪", "神戸",
    "奈良", "和歌山", "鳥取", "松江", "岡山", "広島", "山口",
    "徳島", "高松", "松山", "高知", "福岡", "佐賀", "長崎",
    "熊本", "大分", "宮崎", "鹿児島", "那覇"
]

# チェーン店舗の除外リスト（正規表現パターン）
CHAIN_STORE_PATTERNS = [
    # コンビニ
    r"セブン.*イレブン|7-11|セブンイレブン",
    r"ローソン|LAWSON",
    r"ファミリーマート|FamilyMart",
    r"ミニストップ|MINISTOP",
    r"デイリーヤマザキ|Daily Yamazaki",
    
    # ファストフード
    r"マクドナルド|McDonald",
    r"モスバーガー|MOS Burger",
    r"ロッテリア|Lotteria",
    r"フレッシュネスバーガー|Freshness Burger",
    r"バーガーキング|Burger King",
    r"ケンタッキー|KFC",
    r"ドミノ.*ピザ|Domino",
    r"ピザハット|Pizza Hut",
    r"すき家|SUKIYA",
    r"吉野家|Yoshinoya",
    r"松屋|Matsuya",
    r"なか卯|Nakau",
    r"ココス|COCO'S",
    r"ガスト|Gusto",
    r"ジョイフル|Joyfull",
    r"デニーズ|Denny's",
    r"サイゼリヤ|Saizeriya",
    
    # 居酒屋チェーン
    r"白木屋|Shirokiya",
    r"魚民|Uotami",
    r"和民|Watami",
    r"はなの舞|Hananomai",
    r"金の蔵|Kin no Kura",
    r"鳥貴族|Torikizoku",
    r"串カツ田中|Kushikatsu Tanaka",
    r"甘太郎|Amataro",
    r"ビッグエコー|Big Echo",
    r"カラオケ.*ビッグエコー",
    r"トライアル|Trial",
    r"すしざんまい|Sushizanmai",
    r"ヴィクトリアステーション|Victoria Station",
    r"ココス|COCO'S",
    
    # その他チェーン
    r"スターバックス|Starbucks",
    r"タリーズ|Tully's",
    r"ドトール|Doutor",
    r"コメダ珈琲|Komeda",
]

# リトライ設定
MAX_RETRIES = 3
RETRY_DELAY = 2  # 秒

# リクエスト間隔（秒）
REQUEST_DELAY = 1.0

# Google Places API設定
PLACES_API_MAX_REQUESTS_PER_SECOND = 10
PLACES_API_BATCH_SIZE = 10

