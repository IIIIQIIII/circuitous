"""
Vectorization Module

Converts text chunks into vector representations using pre-trained GloVe embeddings.
"""

import numpy as np
from typing import List, Dict, Optional
import warnings

# Suppress gensim deprecation warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)


class GloVeVectorizer:
    """Convert text chunks to vectors using GloVe embeddings."""

    def __init__(self, glove_path: Optional[str] = None, embedding_dim: int = 300):
        """
        Initialize the vectorizer.

        Args:
            glove_path: Path to GloVe embeddings file (e.g., glove.840B.300d.txt)
            embedding_dim: Dimension of word embeddings (default: 300)
        """
        self.glove_path = glove_path
        self.embedding_dim = embedding_dim
        self.word_vectors = {}
        self.vocab_size = 0

        if glove_path:
            self.load_glove_embeddings()

    def load_glove_embeddings(self):
        """Load pre-trained GloVe embeddings from file."""
        print(f"Loading GloVe embeddings from {self.glove_path}...")
        print("This may take a few minutes...")

        try:
            with open(self.glove_path, 'r', encoding='utf-8') as f:
                for line in f:
                    values = line.split()
                    word = values[0]
                    vector = np.array(values[1:], dtype='float32')

                    # Verify dimension
                    if len(vector) == self.embedding_dim:
                        self.word_vectors[word] = vector

            self.vocab_size = len(self.word_vectors)
            print(f"✓ Loaded {self.vocab_size:,} word vectors")

        except FileNotFoundError:
            print(f"✗ GloVe file not found: {self.glove_path}")
            print("\nPlease download GloVe embeddings:")
            print("1. Visit: https://nlp.stanford.edu/projects/glove/")
            print("2. Download: glove.840B.300d.zip (2.03 GB)")
            print("3. Extract to: circuitous/embeddings/")
            raise

    def load_glove_gensim(self):
        """Alternative: Load GloVe using gensim (slower but more memory efficient)."""
        from gensim.models import KeyedVectors
        from gensim.scripts.glove2word2vec import glove2word2vec

        print(f"Converting GloVe to word2vec format...")
        temp_file = self.glove_path.replace('.txt', '_w2v.txt')

        # Convert GloVe format to word2vec format
        glove2word2vec(self.glove_path, temp_file)

        print(f"Loading embeddings with gensim...")
        self.model = KeyedVectors.load_word2vec_format(temp_file, binary=False)
        self.vocab_size = len(self.model)
        print(f"✓ Loaded {self.vocab_size:,} word vectors")

    def get_word_vector(self, word: str) -> Optional[np.ndarray]:
        """
        Get vector for a single word.

        Args:
            word: Word to vectorize

        Returns:
            Vector array or None if word not in vocabulary
        """
        word_lower = word.lower()
        return self.word_vectors.get(word_lower)

    def vectorize_chunk(self, chunk: str) -> np.ndarray:
        """
        Convert a text chunk to a single vector by averaging word vectors.

        Args:
            chunk: Text chunk to vectorize

        Returns:
            Vector representation of the chunk (mean of word vectors)
        """
        words = chunk.lower().split()
        vectors = []

        for word in words:
            vec = self.get_word_vector(word)
            if vec is not None:
                vectors.append(vec)

        if not vectors:
            # Return zero vector if no words found in vocabulary
            return np.zeros(self.embedding_dim)

        # Average all word vectors
        chunk_vector = np.mean(vectors, axis=0)
        return chunk_vector

    def vectorize_chunks(self, chunks: List[str]) -> np.ndarray:
        """
        Convert multiple text chunks to vectors.

        Args:
            chunks: List of text chunks

        Returns:
            2D array of shape (num_chunks, embedding_dim)
        """
        vectors = []
        for chunk in chunks:
            vec = self.vectorize_chunk(chunk)
            vectors.append(vec)

        return np.array(vectors)

    def vectorize_with_coverage(self, chunks: List[str]) -> Dict:
        """
        Vectorize chunks and return coverage statistics.

        Args:
            chunks: List of text chunks

        Returns:
            Dictionary with vectors and coverage statistics
        """
        vectors = []
        total_words = 0
        covered_words = 0

        for chunk in chunks:
            words = chunk.lower().split()
            chunk_vectors = []

            for word in words:
                total_words += 1
                vec = self.get_word_vector(word)
                if vec is not None:
                    chunk_vectors.append(vec)
                    covered_words += 1

            if chunk_vectors:
                chunk_vector = np.mean(chunk_vectors, axis=0)
            else:
                chunk_vector = np.zeros(self.embedding_dim)

            vectors.append(chunk_vector)

        coverage = (covered_words / total_words * 100) if total_words > 0 else 0

        return {
            'vectors': np.array(vectors),
            'num_chunks': len(chunks),
            'total_words': total_words,
            'covered_words': covered_words,
            'coverage_percent': coverage
        }


def test_vectorizer():
    """Test the vectorizer with mock embeddings."""
    print("Testing vectorizer with mock embeddings...")

    # Create mock vectorizer (without loading real GloVe)
    vectorizer = GloVeVectorizer(glove_path=None, embedding_dim=300)

    # Add mock word vectors
    np.random.seed(42)
    mock_words = ['company', 'financial', 'revenue', 'profit', 'business']
    for word in mock_words:
        vectorizer.word_vectors[word] = np.random.randn(300).astype('float32')

    # Test chunks
    chunks = [
        "The company financial performance was strong",
        "Revenue and profit increased significantly",
        "Business operations expanded this year"
    ]

    result = vectorizer.vectorize_with_coverage(chunks)

    print(f"✓ Vectorization test")
    print(f"  Number of chunks: {result['num_chunks']}")
    print(f"  Vector shape: {result['vectors'].shape}")
    print(f"  Vocabulary coverage: {result['coverage_percent']:.1f}%")
    print(f"  Covered words: {result['covered_words']}/{result['total_words']}")


if __name__ == '__main__':
    test_vectorizer()
