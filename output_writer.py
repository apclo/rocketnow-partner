"""出力モジュール"""
import os
import json
import sqlite3
import csv
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd
import config
import logging

logger = logging.getLogger(__name__)


class OutputWriter:
    """各種形式でデータを出力するクラス"""
    
    def __init__(self, output_dir: str = None):
        """
        Args:
            output_dir: 出力ディレクトリ
        """
        self.output_dir = output_dir or config.OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)
    
    def write_csv(self, stores: List[Dict], filename: str = "restaurants.csv") -> str:
        """
        CSV形式で出力（Excel互換、BOM付きUTF-8）
        
        Args:
            stores: 店舗データリスト
            filename: 出力ファイル名
            
        Returns:
            出力ファイルパス
        """
        filepath = os.path.join(self.output_dir, filename)
        
        # 日本語ヘッダー
        headers = [
            '店舗名', '電話番号', 'ウェブサイト', '住所', 'カテゴリ',
            '評価', '都市', 'Place ID', 'URL', '取得日時'
        ]
        
        rows = []
        for store in stores:
            rows.append([
                store.get('name', ''),
                store.get('phone', ''),
                store.get('website', ''),
                store.get('address', ''),
                store.get('category', ''),
                store.get('rating', ''),
                store.get('city', ''),
                store.get('place_id', ''),
                store.get('url', ''),
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ])
        
        # BOM付きUTF-8で書き込み
        with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)
        
        logger.info(f"CSV出力完了: {filepath} ({len(stores)}件)")
        return filepath
    
    def write_json(self, stores: List[Dict], filename: str = "restaurants.json") -> str:
        """
        JSON形式で出力
        
        Args:
            stores: 店舗データリスト
            filename: 出力ファイル名
            
        Returns:
            出力ファイルパス
        """
        filepath = os.path.join(self.output_dir, filename)
        
        output_data = {
            'metadata': {
                'total_stores': len(stores),
                'generated_at': datetime.now().isoformat(),
                'version': '1.0'
            },
            'stores': stores
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"JSON出力完了: {filepath} ({len(stores)}件)")
        return filepath
    
    def write_sqlite(self, stores: List[Dict], filename: str = "restaurants.db") -> str:
        """
        SQLite形式で出力
        
        Args:
            stores: 店舗データリスト
            filename: 出力ファイル名
            
        Returns:
            出力ファイルパス
        """
        filepath = os.path.join(self.output_dir, filename)
        
        conn = sqlite3.connect(filepath)
        cursor = conn.cursor()
        
        # テーブル作成
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                store_id TEXT,
                name TEXT,
                phone TEXT,
                website TEXT,
                address TEXT,
                category TEXT,
                rating REAL,
                city TEXT,
                place_id TEXT,
                url TEXT,
                location_lat REAL,
                location_lng REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # データ挿入
        for store in stores:
            location = store.get('location', {})
            cursor.execute('''
                INSERT INTO stores (
                    store_id, name, phone, website, address, category,
                    rating, city, place_id, url, location_lat, location_lng
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                store.get('store_id', ''),
                store.get('name', ''),
                store.get('phone', ''),
                store.get('website', ''),
                store.get('address', ''),
                store.get('category', ''),
                store.get('rating'),
                store.get('city', ''),
                store.get('place_id', ''),
                store.get('url', ''),
                location.get('lat') if location else None,
                location.get('lng') if location else None
            ))
        
        conn.commit()
        conn.close()
        
        logger.info(f"SQLite出力完了: {filepath} ({len(stores)}件)")
        return filepath
    
    def write_report(self, stats: Dict[str, Any], filename: str = "report.md") -> str:
        """
        Markdown形式のレポートを出力
        
        Args:
            stats: 統計情報
            filename: 出力ファイル名
            
        Returns:
            出力ファイルパス
        """
        filepath = os.path.join(self.output_dir, filename)
        
        report_lines = [
            "# 飲食店舗収集レポート",
            "",
            f"**生成日時**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S JST')}",
            "",
            "## 収集サマリー",
            "",
            f"- **総取得店舗数**: {stats.get('total_stores', 0)}件",
            f"- **チェーン除外後**: {stats.get('filtered_stores', 0)}件",
            f"- **Place ID付与率**: {stats.get('place_id_rate', 0):.1f}%",
            f"- **電話番号取得率**: {stats.get('phone_rate', 0):.1f}%",
            f"- **ウェブサイト取得率**: {stats.get('website_rate', 0):.1f}%",
            "",
            "## 詳細統計",
            "",
            f"- **除外チェーン店舗数**: {stats.get('excluded_count', 0)}件",
            f"- **Google Places API呼び出し数**: {stats.get('api_calls', 0)}回",
            "",
            "## 都市別集計",
            "",
        ]
        
        # 都市別集計
        city_stats = stats.get('city_stats', {})
        if city_stats:
            report_lines.append("| 都市 | 店舗数 |")
            report_lines.append("|------|--------|")
            for city, count in sorted(city_stats.items(), key=lambda x: -x[1]):
                report_lines.append(f"| {city} | {count} |")
        else:
            report_lines.append("データなし")
        
        report_lines.extend([
            "",
            "## 除外されたチェーンブランド",
            "",
        ])
        
        # 除外ブランド
        excluded_brands = stats.get('excluded_brands', {})
        if excluded_brands:
            report_lines.append("| ブランド | 除外数 |")
            report_lines.append("|----------|--------|")
            for brand, count in sorted(excluded_brands.items(), key=lambda x: -x[1]):
                report_lines.append(f"| {brand} | {count} |")
        else:
            report_lines.append("なし")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))
        
        logger.info(f"レポート出力完了: {filepath}")
        return filepath

