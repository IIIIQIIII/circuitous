"""
Text Extraction and Cleaning Module

Extracts MD&A section from 10-K JSON files and performs text cleaning.
"""

import json
import re
from typing import Dict, Optional
from bs4 import BeautifulSoup


class TextExtractor:
    """Extract and clean MD&A text from 10-K filings."""

    def __init__(self):
        """Initialize the text extractor."""
        self.mda_section_key = "section_7"  # MD&A is typically Item 7

    def load_10k_json(self, filepath: str) -> Dict:
        """
        Load 10-K data from JSON file.

        Args:
            filepath: Path to JSON file

        Returns:
            Dictionary containing 10-K data
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data

    def extract_mda(self, data: Dict) -> Optional[str]:
        """
        Extract MD&A section from 10-K data.

        Args:
            data: Dictionary containing 10-K sections

        Returns:
            MD&A text or None if not found
        """
        # Try section_7 (Item 7 - MD&A)
        mda_text = data.get('section_7', '')

        # Fallback: try other common MD&A keys
        if not mda_text or len(mda_text) < 100:
            for key in ['section_7a', 'item_7', 'mda']:
                mda_text = data.get(key, '')
                if mda_text and len(mda_text) >= 100:
                    break

        if not mda_text or len(mda_text) < 100:
            return None

        return mda_text

    def clean_text(self, text: str) -> str:
        """
        Clean MD&A text by removing HTML, special characters, etc.

        Args:
            text: Raw MD&A text

        Returns:
            Cleaned text
        """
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

        # Remove numbers-only tokens (likely tables/financial data)
        text = re.sub(r'\b\d+\b', '', text)

        # Remove common table artifacts
        text = re.sub(r'\b(Item|Table|Page|See Note)\b', '', text, flags=re.IGNORECASE)

        # Normalize whitespace again
        text = re.sub(r'\s+', ' ', text)

        # Strip leading/trailing whitespace
        text = text.strip()

        return text

    def extract_and_clean(self, filepath: str) -> Optional[Dict]:
        """
        Complete extraction and cleaning pipeline.

        Args:
            filepath: Path to 10-K JSON file

        Returns:
            Dictionary with metadata and cleaned text, or None if extraction failed
        """
        # Load data
        data = self.load_10k_json(filepath)

        # Extract MD&A
        mda_text = self.extract_mda(data)
        if not mda_text:
            return None

        # Clean text
        cleaned_text = self.clean_text(mda_text)

        # Minimum length threshold (MD&A should be substantial)
        if len(cleaned_text.split()) < 500:
            return None

        return {
            'cik': data.get('cik', ''),
            'year': data.get('year', ''),
            'filename': data.get('filename', ''),
            'raw_text': mda_text,
            'cleaned_text': cleaned_text,
            'word_count': len(cleaned_text.split())
        }


def test_extractor():
    """Test the text extractor on a sample file."""
    extractor = TextExtractor()

    # Test on first file
    test_file = '/home/jovyan/work/circuitous/data_10k_2020/1000045_2020.json'

    result = extractor.extract_and_clean(test_file)

    if result:
        print(f"✓ Successfully extracted MD&A")
        print(f"  CIK: {result['cik']}")
        print(f"  Year: {result['year']}")
        print(f"  Word count: {result['word_count']}")
        print(f"  First 200 chars: {result['cleaned_text'][:200]}...")
    else:
        print("✗ Failed to extract MD&A")


if __name__ == '__main__':
    test_extractor()
