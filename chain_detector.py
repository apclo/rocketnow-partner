"""チェーン店舗判定モジュール"""
import re
from typing import List, Dict, Optional


class ChainStoreDetector:
    """チェーン店舗を判定するクラス"""
    
    def __init__(self, patterns: List[str]):
        """
        Args:
            patterns: チェーン店舗名の正規表現パターンリスト
        """
        self.patterns = [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
    
    def is_chain_store(self, store_name: str) -> bool:
        """
        店舗名がチェーン店舗かどうかを判定
        
        Args:
            store_name: 店舗名
            
        Returns:
            チェーン店舗の場合True
        """
        if not store_name:
            return False
        
        store_name_normalized = self._normalize(store_name)
        
        for pattern in self.patterns:
            if pattern.search(store_name_normalized):
                return True
        
        return False
    
    def _normalize(self, text: str) -> str:
        """
        テキストを正規化（全角・半角統一など）
        
        Args:
            text: 正規化するテキスト
            
        Returns:
            正規化されたテキスト
        """
        # 全角英数字を半角に変換
        text = text.translate(str.maketrans(
            '０１２３４５６７８９ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ',
            '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
        ))
        return text
    
    def detect_chain_brand(self, store_name: str) -> Optional[str]:
        """
        店舗名からチェーンブランド名を検出
        
        Args:
            store_name: 店舗名
            
        Returns:
            検出されたブランド名、なければNone
        """
        if not store_name:
            return None
        
        store_name_normalized = self._normalize(store_name)
        
        # パターンとブランド名のマッピング
        brand_mapping = {
            r"セブン.*イレブン|7-11": "セブンイレブン",
            r"ローソン": "ローソン",
            r"ファミリーマート": "ファミリーマート",
            r"マクドナルド": "マクドナルド",
            r"すき家": "すき家",
            r"吉野家": "吉野家",
            r"松屋": "松屋",
            r"白木屋": "白木屋",
            r"魚民": "魚民",
            r"和民": "和民",
            r"鳥貴族": "鳥貴族",
            r"ココス": "ココス",
            r"ガスト": "ガスト",
            r"サイゼリヤ": "サイゼリヤ",
            r"スターバックス": "スターバックス",
            r"トライアル": "トライアル",
            r"すしざんまい": "すしざんまい",
            r"ビッグエコー": "ビッグエコー",
            r"ヴィクトリアステーション": "ヴィクトリアステーション",
        }
        
        for pattern_str, brand_name in brand_mapping.items():
            pattern = re.compile(pattern_str, re.IGNORECASE)
            if pattern.search(store_name_normalized):
                return brand_name
        
        return None

