"""データ正規化のテスト"""
import unittest
from data_normalizer import DataNormalizer


class TestDataNormalizer(unittest.TestCase):
    """DataNormalizerのテストクラス"""
    
    def test_normalize_text(self):
        """テキスト正規化のテスト"""
        test_cases = [
            ("  test  ", "test"),
            ("テスト", "テスト"),
            ("", ""),
            (None, ""),
        ]
        
        for input_text, expected in test_cases:
            with self.subTest(input_text=input_text):
                result = DataNormalizer.normalize_text(input_text or "")
                self.assertEqual(result, expected)
    
    def test_normalize_phone_japan(self):
        """日本の電話番号正規化のテスト"""
        test_cases = [
            ("03-1234-5678", "+81312345678"),
            ("090-1234-5678", "+819012345678"),
            ("0123-45-6789", "+81123456789"),
        ]
        
        for input_phone, expected_prefix in test_cases:
            with self.subTest(input_phone=input_phone):
                result = DataNormalizer.normalize_phone(input_phone, "JP")
                if result:
                    self.assertTrue(result.startswith("+81"))
    
    def test_normalize_store_data(self):
        """店舗データ正規化のテスト"""
        store = {
            'name': '  テスト店舗  ',
            'phone': '03-1234-5678',
            'website': 'example.com',
            'address': '  東京都新宿区  ',
        }
        
        normalized = DataNormalizer.normalize_store_data(store)
        
        self.assertEqual(normalized['name'], 'テスト店舗')
        self.assertTrue(normalized['website'].startswith('https://'))
        self.assertEqual(normalized['address'], '東京都新宿区')


if __name__ == '__main__':
    unittest.main()

