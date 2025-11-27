"""Uber Eatsスクレイパーモジュール"""
import time
import re
import requests
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import config
import logging

logger = logging.getLogger(__name__)


class UberEatsScraper:
    """Uber Eatsから店舗情報を取得するクラス"""
    
    def __init__(self):
        """初期化"""
        self.proxy_url = (
            f"http://{config.BRIGHTDATA_USERNAME}:{config.BRIGHTDATA_PASSWORD}"
            f"@{config.BRIGHTDATA_ENDPOINT}"
        )
        self.session = requests.Session()
        self.session.proxies = {
            'http': self.proxy_url,
            'https': self.proxy_url
        }
    
    def get_stores_by_city(self, city: str, max_pages: int = 20) -> List[Dict]:
        """
        指定都市の店舗一覧を取得
        
        Args:
            city: 都市名
            max_pages: 最大ページ数
            
        Returns:
            店舗情報のリスト
        """
        stores = []
        url = f"{config.UBER_EATS_BASE_URL}/category/{city}"
        
        logger.info(f"都市 '{city}' の店舗取得を開始")
        
        try:
            # Seleniumでページを開く
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument(f'--proxy-server={self.proxy_url}')
            
            driver = webdriver.Chrome(options=chrome_options)
            
            try:
                driver.get(url)
                time.sleep(3)  # ページ読み込み待機
                
                # ページネーション処理
                page = 1
                while page <= max_pages:
                    logger.info(f"ページ {page} を処理中...")
                    
                    # 店舗カードを取得
                    store_cards = driver.find_elements(
                        By.CSS_SELECTOR, 
                        '[data-testid="store-card"], [class*="store-card"], a[href*="/store/"]'
                    )
                    
                    if not store_cards:
                        logger.warning(f"ページ {page} で店舗カードが見つかりませんでした")
                        break
                    
                    for card in store_cards:
                        try:
                            store_info = self._extract_store_info(card, driver)
                            if store_info:
                                stores.append(store_info)
                        except Exception as e:
                            logger.error(f"店舗情報の抽出エラー: {e}")
                            continue
                    
                    # 次のページへ
                    try:
                        next_button = driver.find_element(
                            By.CSS_SELECTOR,
                            'button[aria-label*="次"], a[aria-label*="次"], [class*="next"]'
                        )
                        if next_button.is_enabled():
                            next_button.click()
                            time.sleep(config.REQUEST_DELAY)
                            page += 1
                        else:
                            break
                    except Exception:
                        # 次のページボタンが見つからない場合は終了
                        break
                
            finally:
                driver.quit()
        
        except Exception as e:
            logger.error(f"都市 '{city}' の取得エラー: {e}")
        
        logger.info(f"都市 '{city}' で {len(stores)} 件の店舗を取得")
        return stores
    
    def _extract_store_info(self, card_element, driver) -> Optional[Dict]:
        """
        店舗カードから情報を抽出
        
        Args:
            card_element: Selenium要素
            driver: WebDriverインスタンス
            
        Returns:
            店舗情報辞書
        """
        try:
            # 店舗名
            name_elem = card_element.find_element(
                By.CSS_SELECTOR, 
                'h3, [class*="store-name"], [data-testid*="name"]'
            )
            name = name_elem.text.strip() if name_elem else ""
            
            # 店舗URL
            link_elem = card_element.find_element(By.TAG_NAME, 'a')
            store_url = link_elem.get_attribute('href') if link_elem else ""
            
            # 店舗IDをURLから抽出
            store_id = ""
            if store_url:
                match = re.search(r'/store/([^/?]+)', store_url)
                if match:
                    store_id = match.group(1)
            
            # カテゴリ
            category = ""
            try:
                category_elem = card_element.find_element(
                    By.CSS_SELECTOR,
                    '[class*="category"], [class*="cuisine"]'
                )
                category = category_elem.text.strip() if category_elem else ""
            except Exception:
                pass
            
            # 評価・配送時間など（オプション）
            rating = ""
            delivery_time = ""
            try:
                rating_elem = card_element.find_element(
                    By.CSS_SELECTOR,
                    '[class*="rating"], [aria-label*="評価"]'
                )
                rating = rating_elem.text.strip() if rating_elem else ""
            except Exception:
                pass
            
            return {
                'store_id': store_id,
                'name': name,
                'url': store_url,
                'category': category,
                'rating': rating,
                'delivery_time': delivery_time,
                'city': '',  # 後で設定
                'source': 'ubereats'
            }
        
        except Exception as e:
            logger.debug(f"店舗情報抽出エラー: {e}")
            return None
    
    def get_all_stores(self, cities: List[str] = None) -> List[Dict]:
        """
        複数都市の店舗を取得
        
        Args:
            cities: 都市名リスト（Noneの場合はconfigから取得）
            
        Returns:
            全店舗情報のリスト
        """
        if cities is None:
            cities = config.JAPANESE_CITIES
        
        all_stores = []
        
        for city in cities:
            stores = self.get_stores_by_city(city)
            for store in stores:
                store['city'] = city
            all_stores.extend(stores)
            time.sleep(config.REQUEST_DELAY)
        
        return all_stores

