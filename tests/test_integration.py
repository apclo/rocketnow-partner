"""統合テスト"""
import unittest
import os
import tempfile
import shutil
from chain_detector import ChainStoreDetector
from data_normalizer import DataNormalizer
from output_writer import OutputWriter
import config


class TestIntegration(unittest.TestCase):
    """統合テストクラス"""
    
    def setUp(self):
        """テスト前の準備"""
        self.temp_dir = tempfile.mkdtemp()
        self.detector = ChainStoreDetector(config.CHAIN_STORE_PATTERNS)
        self.normalizer = DataNormalizer()
        self.writer = OutputWriter(self.temp_dir)
    
    def tearDown(self):
        """テスト後のクリーンアップ"""
        shutil.rmtree(self.temp_dir)
    
    def test_end_to_end_processing(self):
        """エンドツーエンドの処理テスト"""
        # サンプル店舗データ
        stores = [
            {
                'store_id': 'test1',
                'name': '個人経営のラーメン屋',
                'phone': '03-1234-5678',
                'website': 'example.com',
                'address': '東京都新宿区',
                'category': 'ラーメン',
                'city': '東京',
            },
            {
                'store_id': 'test2',
                'name': 'マクドナルド 新宿店',
                'phone': '03-9999-9999',
                'website': 'mcdonalds.co.jp',
                'address': '東京都新宿区',
                'category': 'ファストフード',
                'city': '東京',
            },
        ]
        
        # チェーン店舗除外
        filtered = [
            s for s in stores
            if not self.detector.is_chain_store(s['name'])
        ]
        
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]['name'], '個人経営のラーメン屋')
        
        # データ正規化
        normalized = [self.normalizer.normalize_store_data(s) for s in filtered]
        
        # 出力
        csv_path = self.writer.write_csv(normalized, 'test.csv')
        json_path = self.writer.write_json(normalized, 'test.json')
        db_path = self.writer.write_sqlite(normalized, 'test.db')
        
        # ファイルが生成されているか確認
        self.assertTrue(os.path.exists(csv_path))
        self.assertTrue(os.path.exists(json_path))
        self.assertTrue(os.path.exists(db_path))
    
    def test_chain_detection_and_exclusion(self):
        """チェーン店舗検出と除外のテスト"""
        stores = [
            {'name': 'セブンイレブン 新宿店'},
            {'name': 'ローソン 渋谷店'},
            {'name': '個人経営のカフェ'},
            {'name': 'すき家 池袋店'},
            {'name': '地元の居酒屋'},
        ]
        
        filtered = [
            s for s in stores
            if not self.detector.is_chain_store(s['name'])
        ]
        
        self.assertEqual(len(filtered), 2)
        self.assertIn({'name': '個人経営のカフェ'}, filtered)
        self.assertIn({'name': '地元の居酒屋'}, filtered)


if __name__ == '__main__':
    unittest.main()

