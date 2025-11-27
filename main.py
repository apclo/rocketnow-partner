"""メイン実行スクリプト"""
import logging
import sys
from datetime import datetime
from typing import List, Dict
import config
from scraper import UberEatsScraper
from places_api import PlacesAPI
from chain_detector import ChainStoreDetector
from data_normalizer import DataNormalizer
from output_writer import OutputWriter

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def main():
    """メイン処理"""
    logger.info("=" * 60)
    logger.info("日本全国飲食店舗収集ツール - 実行開始")
    logger.info("=" * 60)
    
    # 設定確認
    if not config.BRIGHTDATA_USERNAME or not config.BRIGHTDATA_PASSWORD:
        logger.error("BrightData認証情報が設定されていません。.envファイルを確認してください。")
        return
    
    if not config.GOOGLE_PLACES_API_KEY:
        logger.error("Google Places APIキーが設定されていません。.envファイルを確認してください。")
        return
    
    # 初期化
    scraper = UberEatsScraper()
    places_api = PlacesAPI(config.GOOGLE_PLACES_API_KEY)
    chain_detector = ChainStoreDetector(config.CHAIN_STORE_PATTERNS)
    normalizer = DataNormalizer()
    writer = OutputWriter()
    
    # 統計情報
    stats = {
        'total_stores': 0,
        'filtered_stores': 0,
        'excluded_count': 0,
        'excluded_brands': {},
        'city_stats': {},
        'place_id_count': 0,
        'phone_count': 0,
        'website_count': 0,
        'api_calls': 0
    }
    
    # 全店舗取得
    logger.info("店舗情報の取得を開始...")
    all_stores = scraper.get_all_stores()
    stats['total_stores'] = len(all_stores)
    logger.info(f"取得完了: {stats['total_stores']}件")
    
    # 全店舗IDリストを保存
    all_store_ids = [s.get('store_id') for s in all_stores if s.get('store_id')]
    writer.write_json(
        {'store_ids': all_store_ids},
        'all_stores_list.json'
    )
    
    # チェーン店舗の除外
    logger.info("チェーン店舗の除外処理を開始...")
    filtered_stores = []
    excluded_stores = []
    
    for store in all_stores:
        store_name = store.get('name', '')
        if chain_detector.is_chain_store(store_name):
            brand = chain_detector.detect_chain_brand(store_name)
            if brand:
                stats['excluded_brands'][brand] = stats['excluded_brands'].get(brand, 0) + 1
            excluded_stores.append(store)
            stats['excluded_count'] += 1
        else:
            filtered_stores.append(store)
    
    stats['filtered_stores'] = len(filtered_stores)
    logger.info(f"除外完了: {stats['excluded_count']}件のチェーン店舗を除外")
    
    # 除外店舗リストを保存
    writer.write_json(excluded_stores, 'excluded_stores.json')
    
    # データ正規化
    logger.info("データの正規化を開始...")
    normalized_stores = [normalizer.normalize_store_data(s) for s in filtered_stores]
    
    # Google Places APIで補完
    logger.info("Google Places APIで情報を補完中...")
    enriched_stores = places_api.enrich_stores_batch(normalized_stores)
    stats['api_calls'] = places_api.api_calls
    
    # 統計計算
    for store in enriched_stores:
        city = store.get('city', '')
        if city:
            stats['city_stats'][city] = stats['city_stats'].get(city, 0) + 1
        
        if store.get('place_id'):
            stats['place_id_count'] += 1
        if store.get('phone'):
            stats['phone_count'] += 1
        if store.get('website'):
            stats['website_count'] += 1
    
    # 取得率計算
    if stats['filtered_stores'] > 0:
        stats['place_id_rate'] = (stats['place_id_count'] / stats['filtered_stores']) * 100
        stats['phone_rate'] = (stats['phone_count'] / stats['filtered_stores']) * 100
        stats['website_rate'] = (stats['website_count'] / stats['filtered_stores']) * 100
    else:
        stats['place_id_rate'] = 0
        stats['phone_rate'] = 0
        stats['website_rate'] = 0
    
    # 出力
    logger.info("データの出力を開始...")
    
    # CSV出力（営業向け）
    writer.write_csv(enriched_stores, 'restaurants.csv')
    writer.write_csv(enriched_stores, '営業リスト.csv')
    
    # JSON出力
    writer.write_json(enriched_stores, 'restaurants.json')
    
    # SQLite出力
    writer.write_sqlite(enriched_stores, 'restaurants.db')
    
    # レポート出力
    writer.write_report(stats, 'report.md')
    
    # 完了ログ
    logger.info("=" * 60)
    logger.info("処理完了")
    logger.info(f"総取得: {stats['total_stores']}件")
    logger.info(f"チェーン除外後: {stats['filtered_stores']}件")
    logger.info(f"Place ID付与率: {stats['place_id_rate']:.1f}%")
    logger.info(f"電話番号取得率: {stats['phone_rate']:.1f}%")
    logger.info(f"ウェブサイト取得率: {stats['website_rate']:.1f}%")
    logger.info(f"API呼び出し数: {stats['api_calls']}回")
    logger.info("=" * 60)


if __name__ == '__main__':
    main()

