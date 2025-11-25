"""
Text Chunking Module

Divides cleaned text into sequential chunks of approximately 250 words each.
"""

from typing import List


class TextChunker:
    """Divide text into fixed-size chunks."""

    def __init__(self, chunk_size: int = 250):
        """
        Initialize the text chunker.

        Args:
            chunk_size: Target number of words per chunk (default: 250)
        """
        self.chunk_size = chunk_size

    def chunk_text(self, text: str) -> List[str]:
        """
        Divide text into chunks of approximately chunk_size words.

        Args:
            text: Cleaned text to chunk

        Returns:
            List of text chunks
        """
        if not text:
            return []

        # Split into words
        words = text.split()

        # Create chunks
        chunks = []
        for i in range(0, len(words), self.chunk_size):
            chunk_words = words[i:i + self.chunk_size]
            chunk = ' '.join(chunk_words)
            chunks.append(chunk)

        return chunks

    def chunk_with_metadata(self, text: str) -> List[dict]:
        """
        Divide text into chunks with metadata.

        Args:
            text: Cleaned text to chunk

        Returns:
            List of dictionaries with chunk text and metadata
        """
        chunks = self.chunk_text(text)

        chunks_with_metadata = []
        for idx, chunk in enumerate(chunks):
            chunks_with_metadata.append({
                'chunk_id': idx,
                'text': chunk,
                'word_count': len(chunk.split()),
                'char_count': len(chunk)
            })

        return chunks_with_metadata


def test_chunker():
    """Test the text chunker."""
    # Sample text
    sample_text = "This is a test sentence. " * 300  # ~300 words

    chunker = TextChunker(chunk_size=250)
    chunks = chunker.chunk_text(sample_text)

    print(f"✓ Text chunking test")
    print(f"  Total words: {len(sample_text.split())}")
    print(f"  Number of chunks: {len(chunks)}")
    print(f"  Chunk 1 word count: {len(chunks[0].split())}")
    if len(chunks) > 1:
        print(f"  Chunk 2 word count: {len(chunks[1].split())}")

    # Test with metadata
    chunks_meta = chunker.chunk_with_metadata(sample_text)
    print(f"\n  With metadata:")
    print(f"  First chunk metadata: {chunks_meta[0]}")


if __name__ == '__main__':
    test_chunker()
