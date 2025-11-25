"""
Improved Text Extraction Module

Enhanced version that handles edge cases better.
"""

import json
import re
from typing import Dict, Optional
from bs4 import BeautifulSoup


class ImprovedTextExtractor:
    """Enhanced extractor with better fallback strategies."""

    def __init__(self):
        """Initialize the extractor."""
        self.min_word_count = 500  # Minimum words for valid MD&A

    def load_10k_json(self, filepath: str) -> Dict:
        """Load 10-K data from JSON file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data

    def extract_mda(self, data: Dict) -> Optional[str]:
        """
        Extract MD&A section with multiple fallback strategies.

        Strategy:
        1. Try section_7 if substantial
        2. Try section_8 (some companies put MD&A here)
        3. Try concatenating section_7 + section_7A
        4. Try section_15 (sometimes consolidated info here)
        """
        candidates = []

        # Strategy 1: section_7 (standard Item 7)
        sec7 = data.get('section_7', '')
        if sec7:
            cleaned = self.clean_text(sec7)
            word_count = len(cleaned.split())
            if word_count >= self.min_word_count:
                return cleaned
            elif word_count > 100:
                candidates.append(('section_7', cleaned, word_count))

        # Strategy 2: section_8 (Financial Statements - some put MD&A here)
        sec8 = data.get('section_8', '')
        if sec8:
            cleaned = self.clean_text(sec8)
            word_count = len(cleaned.split())
            # Check if it contains MD&A keywords
            if word_count >= self.min_word_count:
                if self._contains_mda_keywords(cleaned):
                    return cleaned
                candidates.append(('section_8', cleaned, word_count))

        # Strategy 3: Combine section_7 + section_7A
        sec7a = data.get('section_7A', '')
        if sec7 and sec7a:
            combined = sec7 + '\n\n' + sec7a
            cleaned = self.clean_text(combined)
            word_count = len(cleaned.split())
            if word_count >= self.min_word_count:
                return cleaned
            candidates.append(('section_7+7A', cleaned, word_count))

        # Strategy 4: section_15 (Exhibits - sometimes has consolidated info)
        sec15 = data.get('section_15', '')
        if sec15:
            cleaned = self.clean_text(sec15)
            word_count = len(cleaned.split())
            if word_count >= self.min_word_count and self._contains_mda_keywords(cleaned):
                return cleaned

        # Strategy 5: Try other sections with MD&A keywords
        for key in ['section_2', 'section_3', 'section_4', 'section_5', 'section_6']:
            section = data.get(key, '')
            if section:
                cleaned = self.clean_text(section)
                word_count = len(cleaned.split())
                if word_count >= self.min_word_count and self._contains_mda_keywords(cleaned):
                    return cleaned

        # If no good candidate found, return the best candidate if any
        if candidates:
            # Sort by word count and return the longest
            candidates.sort(key=lambda x: x[2], reverse=True)
            best_section, best_text, best_count = candidates[0]
            # Lower threshold for best candidate
            if best_count >= 300:
                return best_text

        return None

    def _contains_mda_keywords(self, text: str) -> bool:
        """Check if text contains MD&A related keywords."""
        text_lower = text.lower()
        keywords = [
            "management's discussion",
            "financial condition",
            "results of operations",
            "liquidity",
            "capital resources"
        ]
        matches = sum(1 for kw in keywords if kw in text_lower)
        return matches >= 2

    def clean_text(self, text: str) -> str:
        """Clean MD&A text."""
        if not text:
            return ""

        # Remove HTML tags if present
        soup = BeautifulSoup(text, 'lxml')
        text = soup.get_text()

        # Remove XBRL tags
        text = re.sub(r'<[^>]+>', '', text)

        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)

        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)\[\]]', ' ', text)

        # Remove numbers-only tokens
        text = re.sub(r'\b\d+\b', '', text)

        # Remove common table artifacts
        text = re.sub(r'\b(Item|Table|Page|See Note)\b', '', text, flags=re.IGNORECASE)

        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        return text

    def extract_and_clean(self, filepath: str) -> Optional[Dict]:
        """Complete extraction pipeline."""
        data = self.load_10k_json(filepath)
        mda_text = self.extract_mda(data)

        if not mda_text:
            return None

        cleaned_text = mda_text
        word_count = len(cleaned_text.split())

        # Final validation
        if word_count < 300:
            return None

        return {
            'cik': data.get('cik', ''),
            'year': data.get('year', ''),
            'filename': data.get('filename', ''),
            'raw_text': mda_text,
            'cleaned_text': cleaned_text,
            'word_count': word_count
        }


def test_on_failed_files():
    """Test improved extractor on previously failed files."""
    extractor = ImprovedTextExtractor()

    failed_files = [
        'data_10k_2020/1000230_2020.json',
        'data_10k_2020/1000232_2020.json',
        'data_10k_2020/1003509_2020.json',
        'data_10k_2020/1004155_2020.json',
        'data_10k_2020/1006837_2020.json'
    ]

    print('='*70)
    print('TESTING IMPROVED EXTRACTOR ON FAILED FILES')
    print('='*70)
    print()

    recovered = 0
    for filepath in failed_files:
        try:
            result = extractor.extract_and_clean(filepath)
            if result:
                recovered += 1
                print(f'✓ {filepath}')
                print(f'  Recovered! Word count: {result["word_count"]:,}')
            else:
                print(f'✗ {filepath}')
                print(f'  Still failed')
        except Exception as e:
            print(f'✗ {filepath}')
            print(f'  Error: {e}')
        print()

    print(f'Recovery rate: {recovered}/{len(failed_files)} ({recovered/len(failed_files)*100:.1f}%)')


if __name__ == '__main__':
    test_on_failed_files()
