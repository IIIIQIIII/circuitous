"""
Test Pipeline with Mock Embeddings

Test the complete pipeline on a small sample without requiring GloVe download.
"""

import os
import sys
import numpy as np

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from text_extractor import TextExtractor
from chunker import TextChunker
from path_calculator import PathCalculator


class MockVectorizer:
    """Mock vectorizer for testing without GloVe."""

    def __init__(self, embedding_dim=300):
        self.embedding_dim = embedding_dim
        # Create simple hash-based embeddings for testing
        np.random.seed(42)

    def vectorize_chunk(self, chunk: str) -> np.ndarray:
        """Create deterministic vector based on chunk text."""
        # Use hash of chunk for reproducibility
        chunk_hash = hash(chunk) % (2**31)
        np.random.seed(chunk_hash)
        return np.random.randn(self.embedding_dim).astype('float32')

    def vectorize_with_coverage(self, chunks: list) -> dict:
        """Vectorize chunks with mock embeddings."""
        vectors = [self.vectorize_chunk(chunk) for chunk in chunks]
        return {
            'vectors': np.array(vectors),
            'num_chunks': len(chunks),
            'total_words': sum(len(c.split()) for c in chunks),
            'covered_words': sum(len(c.split()) for c in chunks),
            'coverage_percent': 100.0  # Mock: pretend all words covered
        }


def test_single_file(filepath: str):
    """Test pipeline on a single 10-K file."""
    print("="*60)
    print("Testing Circuitousness Pipeline (Mock Embeddings)")
    print("="*60)

    # Step 1: Text Extraction
    print("\n[1/4] Extracting and cleaning MD&A text...")
    extractor = TextExtractor()
    extracted = extractor.extract_and_clean(filepath)

    if not extracted:
        print("✗ Failed to extract MD&A")
        return

    print(f"✓ Extracted MD&A successfully")
    print(f"  CIK: {extracted['cik']}")
    print(f"  Year: {extracted['year']}")
    print(f"  Word count: {extracted['word_count']:,}")

    # Step 2: Chunking
    print("\n[2/4] Chunking text into ~250 word segments...")
    chunker = TextChunker(chunk_size=250)
    chunks = chunker.chunk_text(extracted['cleaned_text'])

    print(f"✓ Created {len(chunks)} chunks")
    if chunks:
        print(f"  Chunk 1 words: {len(chunks[0].split())}")
        print(f"  Chunk 1 preview: {chunks[0][:100]}...")

    # Step 3: Vectorization (using mock embeddings)
    print("\n[3/4] Vectorizing chunks (using mock embeddings)...")
    vectorizer = MockVectorizer(embedding_dim=300)
    vectorization = vectorizer.vectorize_with_coverage(chunks)
    vectors = vectorization['vectors']

    print(f"✓ Vectorized {len(chunks)} chunks")
    print(f"  Vector shape: {vectors.shape}")
    print(f"  Vocab coverage: {vectorization['coverage_percent']:.1f}%")

    # Step 4: Path Calculation
    print("\n[4/4] Calculating circuitousness score...")
    calculator = PathCalculator()
    result = calculator.calculate_circuitous_score(vectors)

    print(f"✓ Calculated circuitousness metrics")
    print(f"\n{'='*60}")
    print("RESULTS")
    print("="*60)
    print(f"Number of chunks: {result['num_chunks']}")
    print(f"Actual path length: {result['actual_path_length']:.3f}")
    print(f"Shortest path length: {result['shortest_path_length']:.3f}")
    print(f"Circuitous score: {result['circuitous_score']:.3f}")

    if result['circuitous_score'] > 1.2:
        print(f"\nInterpretation: HIGH circuitousness (scattered topics)")
    elif result['circuitous_score'] > 1.05:
        print(f"\nInterpretation: MODERATE circuitousness")
    else:
        print(f"\nInterpretation: LOW circuitousness (direct flow)")

    print("\n" + "="*60)
    print("✓ Pipeline test complete!")
    print("="*60)

    return result


def test_multiple_files(data_dir: str, n_files: int = 5):
    """Test on multiple files and show statistics."""
    import glob

    files = sorted(glob.glob(os.path.join(data_dir, '*.json')))[:n_files]

    print(f"\nTesting on {len(files)} files...\n")

    results = []
    for filepath in files:
        filename = os.path.basename(filepath)
        print(f"\nProcessing: {filename}")
        try:
            result = test_single_file(filepath)
            if result:
                results.append({
                    'file': filename,
                    'num_chunks': result['num_chunks'],
                    'circuitous_score': result['circuitous_score']
                })
        except Exception as e:
            print(f"✗ Error: {e}")

    if results:
        print("\n" + "="*60)
        print("SUMMARY STATISTICS")
        print("="*60)
        scores = [r['circuitous_score'] for r in results]
        print(f"Files processed: {len(results)}")
        print(f"Mean circuitous score: {np.mean(scores):.3f}")
        print(f"Median circuitous score: {np.median(scores):.3f}")
        print(f"Min: {np.min(scores):.3f}")
        print(f"Max: {np.max(scores):.3f}")
        print("\nIndividual results:")
        for r in results:
            print(f"  {r['file']}: {r['circuitous_score']:.3f} ({r['num_chunks']} chunks)")


if __name__ == '__main__':
    # Test on a single file
    test_file = 'data_10k_2020/1000045_2020.json'

    if os.path.exists(test_file):
        test_single_file(test_file)
    else:
        print(f"Test file not found: {test_file}")
        print("Please run from the circuitous/ directory")

    # Optionally test on multiple files
    print("\n\nTesting on multiple files...")
    if os.path.exists('data_10k_2020'):
        test_multiple_files('data_10k_2020', n_files=5)
