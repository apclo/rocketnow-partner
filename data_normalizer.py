"""データ正規化モジュール"""
import re
import unicodedata
import phonenumbers
from typing import Optional, Dict, Any


class DataNormalizer:
    """店舗データの正規化を行うクラス"""
    
    @staticmethod
    def normalize_text(text: str) -> str:
        """
        テキストをNFKC正規化
        
        Args:
            text: 正規化するテキスト
            
        Returns:
            正規化されたテキスト
        """
        if not text:
            return ""
        return unicodedata.normalize("NFKC", text.strip())
    
    @staticmethod
    def normalize_phone(phone: str, country_code: str = "JP") -> Optional[str]:
        """
        電話番号をE.164形式に正規化
        
        Args:
            phone: 電話番号文字列
            country_code: 国コード（デフォルト: JP）
            
        Returns:
            E.164形式の電話番号、パースできない場合はNone
        """
        if not phone:
            return None
        
        # 不要な文字を除去
        phone_cleaned = re.sub(r'[^\d+\-\(\)\s]', '', phone)
        
        try:
            # 国コードを指定してパース
            parsed = phonenumbers.parse(phone_cleaned, country_code)
            if phonenumbers.is_valid_number(parsed):
                return phonenumbers.format_number(
                    parsed, 
                    phonenumbers.PhoneNumberFormat.E164
                )
        except (phonenumbers.NumberParseException, Exception):
            pass
        
        # パースできない場合は、数字のみを抽出して返す
        digits_only = re.sub(r'\D', '', phone)
        if len(digits_only) >= 10:
            # 日本の電話番号として処理
            if digits_only.startswith('0'):
                return f"+81{digits_only[1:]}"
            elif digits_only.startswith('81'):
                return f"+{digits_only}"
            elif len(digits_only) == 10:
                return f"+81{digits_only}"
        
        return None
    
    @staticmethod
    def normalize_store_data(store: Dict[str, Any]) -> Dict[str, Any]:
        """
        店舗データ全体を正規化
        
        Args:
            store: 店舗データ辞書
            
        Returns:
            正規化された店舗データ
        """
        normalized = store.copy()
        
        # テキストフィールドの正規化
        text_fields = ['name', 'address', 'description', 'category']
        for field in text_fields:
            if field in normalized and normalized[field]:
                normalized[field] = DataNormalizer.normalize_text(
                    str(normalized[field])
                )
        
        # 電話番号の正規化
        if 'phone' in normalized:
            normalized['phone'] = DataNormalizer.normalize_phone(
                str(normalized.get('phone', ''))
            )
        
        # URLの正規化
        if 'website' in normalized and normalized['website']:
            url = str(normalized['website']).strip()
            if url and not url.startswith(('http://', 'https://')):
                normalized['website'] = f"https://{url}"
        
        return normalized

