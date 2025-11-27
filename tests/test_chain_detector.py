"""チェーン店舗判定のテスト"""
import unittest
from chain_detector import ChainStoreDetector


class TestChainStoreDetector(unittest.TestCase):
    """ChainStoreDetectorのテストクラス"""
    
    def setUp(self):
        """テスト前の準備"""
        patterns = [
            r"セブン.*イレブン|7-11",
            r"マクドナルド",
            r"すき家",
            r"白木屋",
            r"ココス",
        ]
        self.detector = ChainStoreDetector(patterns)
    
    def test_is_chain_store_positive(self):
        """チェーン店舗の判定（正例）"""
        test_cases = [
            "セブンイレブン 新宿店",
            "7-11 渋谷店",
            "マクドナルド 東京駅前店",
            "すき家 池袋店",
            "白木屋 新宿店",
            "ココス 横浜店",
        ]
        
        for store_name in test_cases:
            with self.subTest(store_name=store_name):
                self.assertTrue(
                    self.detector.is_chain_store(store_name),
                    f"'{store_name}' はチェーン店舗として判定されるべき"
                )
    
    def test_is_chain_store_negative(self):
        """チェーン店舗の判定（負例）"""
        test_cases = [
            "新宿ラーメン屋",
            "渋谷の居酒屋",
            "個人経営のカフェ",
            "地元の寿司屋",
            "家族経営のレストラン",
        ]
        
        for store_name in test_cases:
            with self.subTest(store_name=store_name):
                self.assertFalse(
                    self.detector.is_chain_store(store_name),
                    f"'{store_name}' はチェーン店舗として判定されるべきではない"
                )
    
    def test_detect_chain_brand(self):
        """ブランド名の検出"""
        test_cases = [
            ("セブンイレブン 新宿店", "セブンイレブン"),
            ("すき家 池袋店", "すき家"),
            ("白木屋 新宿店", "白木屋"),
        ]
        
        for store_name, expected_brand in test_cases:
            with self.subTest(store_name=store_name):
                brand = self.detector.detect_chain_brand(store_name)
                self.assertEqual(brand, expected_brand)


if __name__ == '__main__':
    unittest.main()

