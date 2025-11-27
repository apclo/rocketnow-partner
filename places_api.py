"""Google Places API連携モジュール"""
import time
import logging
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import googlemaps
import config

logger = logging.getLogger(__name__)


class PlacesAPI:
    """Google Places APIを使用して店舗情報を補完するクラス"""
    
    def __init__(self, api_key: str):
        """
        Args:
            api_key: Google Places APIキー
        """
        self.client = googlemaps.Client(key=api_key)
        self.api_calls = 0
        self.max_calls_per_second = config.PLACES_API_MAX_REQUESTS_PER_SECOND
    
    def search_place(self, query: str, location: Optional[Dict] = None) -> Optional[Dict]:
        """
        Text Search APIで店舗を検索
        
        Args:
            query: 検索クエリ（店舗名など）
            location: 位置情報（lat, lng）
            
        Returns:
            Place情報、見つからない場合はNone
        """
        try:
            # レート制限チェック
            self._rate_limit()
            
            # Text Search実行
            result = self.client.places(
                query=query,
                language='ja',
                region='jp'
            )
            
            self.api_calls += 1
            
            if result.get('results') and len(result['results']) > 0:
                place = result['results'][0]
                return {
                    'place_id': place.get('place_id'),
                    'name': place.get('name'),
                    'formatted_address': place.get('formatted_address'),
                    'geometry': place.get('geometry'),
                    'rating': place.get('rating'),
                    'types': place.get('types', [])
                }
        
        except Exception as e:
            logger.error(f"Places API検索エラー (query: {query}): {e}")
        
        return None
    
    def get_place_details(self, place_id: str) -> Optional[Dict]:
        """
        Place Details APIで詳細情報を取得
        
        Args:
            place_id: Place ID
            
        Returns:
            詳細情報、取得できない場合はNone
        """
        try:
            # レート制限チェック
            self._rate_limit()
            
            # Place Details実行
            result = self.client.place(
                place_id=place_id,
                language='ja',
                fields=[
                    'name', 'formatted_phone_number', 'website',
                    'formatted_address', 'geometry', 'rating',
                    'opening_hours', 'types'
                ]
            )
            
            self.api_calls += 1
            
            if result.get('result'):
                details = result['result']
                return {
                    'place_id': place_id,
                    'name': details.get('name'),
                    'phone': details.get('formatted_phone_number'),
                    'website': details.get('website'),
                    'address': details.get('formatted_address'),
                    'location': details.get('geometry', {}).get('location'),
                    'rating': details.get('rating'),
                    'opening_hours': details.get('opening_hours'),
                    'types': details.get('types', [])
                }
        
        except Exception as e:
            logger.error(f"Place Details APIエラー (place_id: {place_id}): {e}")
        
        return None
    
    def enrich_store_data(self, store: Dict) -> Dict:
        """
        店舗データをPlaces APIで補完
        
        Args:
            store: 店舗データ
            
        Returns:
            補完された店舗データ
        """
        enriched = store.copy()
        
        # 既にPlace IDがある場合は詳細を取得
        if store.get('place_id'):
            details = self.get_place_details(store['place_id'])
            if details:
                enriched.update({
                    'phone': details.get('phone') or enriched.get('phone'),
                    'website': details.get('website') or enriched.get('website'),
                    'address': details.get('address') or enriched.get('address'),
                    'location': details.get('location') or enriched.get('location'),
                    'rating': details.get('rating') or enriched.get('rating'),
                })
                return enriched
        
        # Place IDがない場合は検索
        query = store.get('name', '')
        if query:
            place = self.search_place(query)
            if place:
                enriched['place_id'] = place['place_id']
                # 詳細情報を取得
                details = self.get_place_details(place['place_id'])
                if details:
                    enriched.update({
                        'phone': details.get('phone'),
                        'website': details.get('website'),
                        'address': details.get('address'),
                        'location': details.get('location'),
                        'rating': details.get('rating'),
                    })
        
        return enriched
    
    def enrich_stores_batch(self, stores: List[Dict], max_workers: int = 5) -> List[Dict]:
        """
        複数店舗を並列で補完
        
        Args:
            stores: 店舗データリスト
            max_workers: 並列実行数
            
        Returns:
            補完された店舗データリスト
        """
        enriched_stores = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_store = {
                executor.submit(self.enrich_store_data, store): store
                for store in stores
            }
            
            for future in as_completed(future_to_store):
                try:
                    enriched = future.result()
                    enriched_stores.append(enriched)
                except Exception as e:
                    store = future_to_store[future]
                    logger.error(f"店舗補完エラー (store: {store.get('name')}): {e}")
                    enriched_stores.append(store)  # エラーでも元データを保持
        
        return enriched_stores
    
    def _rate_limit(self):
        """APIレート制限を考慮した待機"""
        if self.api_calls > 0 and self.api_calls % self.max_calls_per_second == 0:
            time.sleep(1.1)  # 1秒 + マージン

