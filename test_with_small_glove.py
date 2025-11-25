"""
Test Pipeline with Small GloVe Embeddings

Uses a smaller GloVe model (glove.6B.300d) for faster testing.
"""

import os
import sys
import numpy as np
import urllib.request
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from text_extractor import TextExtractor
from chunker import TextChunker
from vectorizer import GloVeVectorizer
from path_calculator import PathCalculator


def download_small_glove():
    """Download smaller GloVe embeddings (glove.6B.300d - ~1GB)."""
    embeddings_dir = 'embeddings'
    os.makedirs(embeddings_dir, exist_ok=True)

    glove_file = os.path.join(embeddings_dir, 'glove.6B.300d.txt')

    if os.path.exists(glove_file):
        print(f"✓ GloVe embeddings already exist: {glove_file}")
        file_size = os.path.getsize(glove_file) / (1024**3)
        print(f"  File size: {file_size:.2f} GB")
        return glove_file

    print("Downloading smaller GloVe embeddings (glove.6B.300d)...")
    print("This is a 400k vocabulary version trained on 6B tokens")
    print("File size: ~990 MB compressed, ~1 GB uncompressed")
    print("")

    url = "http://nlp.stanford.edu/data/glove.6B.zip"
    zip_path = os.path.join(embeddings_dir, 'glove.6B.zip')

    # Download with progress
    def progress_hook(count, block_size, total_size):
        percent = int(count * block_size * 100 / total_size)
        sys.stdout.write(f"\rDownloading: {percent}%")
        sys.stdout.flush()

    print("Downloading...")
    urllib.request.urlretrieve(url, zip_path, progress_hook)
    print("\n✓ Download complete")

    # Extract only the 300d file
    print("\nExtracting glove.6B.300d.txt...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extract('glove.6B.300d.txt', embeddings_dir)

    # Cleanup
    os.remove(zip_path)
    print(f"✓ Extraction complete")
    print(f"✓ GloVe embeddings ready: {glove_file}")

    return glove_file


def test_with_glove(glove_path: str, test_files: list):
    """Test pipeline with real GloVe embeddings."""
    print("\n" + "="*60)
    print("Testing Pipeline with Real GloVe Embeddings")
    print("="*60)

    # Initialize components
    print("\n[1/5] Initializing components...")
    extractor = TextExtractor()
    chunker = TextChunker(chunk_size=250)
    calculator = PathCalculator()

    print("\n[2/5] Loading GloVe embeddings...")
    print("This will take 2-5 minutes depending on your system...")
    vectorizer = GloVeVectorizer(glove_path=glove_path, embedding_dim=300)

    # Process test files
    print(f"\n[3/5] Processing {len(test_files)} test files...")
    results = []

    for filepath in test_files:
        filename = os.path.basename(filepath)
        print(f"\n{'='*60}")
        print(f"Processing: {filename}")
        print("="*60)

        try:
            # Extract
            print("[1/4] Extracting MD&A...")
            extracted = extractor.extract_and_clean(filepath)
            if not extracted:
                print("✗ Failed to extract MD&A")
                continue

            print(f"✓ Extracted {extracted['word_count']:,} words")

            # Chunk
            print("[2/4] Chunking text...")
            chunks = chunker.chunk_text(extracted['cleaned_text'])
            print(f"✓ Created {len(chunks)} chunks")

            # Vectorize
            print("[3/4] Vectorizing with GloVe...")
            vectorization = vectorizer.vectorize_with_coverage(chunks)
            vectors = vectorization['vectors']
            print(f"✓ Vectorized {len(chunks)} chunks")
            print(f"  Vocabulary coverage: {vectorization['coverage_percent']:.1f}%")
            print(f"  Covered words: {vectorization['covered_words']:,}/{vectorization['total_words']:,}")

            # Calculate
            print("[4/4] Calculating circuitousness...")
            metrics = calculator.calculate_circuitous_score(vectors)

            print(f"\n{'='*60}")
            print("RESULTS")
            print("="*60)
            print(f"CIK: {extracted['cik']}")
            print(f"Year: {extracted['year']}")
            print(f"Word count: {extracted['word_count']:,}")
            print(f"Number of chunks: {metrics['num_chunks']}")
            print(f"Actual path length: {metrics['actual_path_length']:.3f}")
            print(f"Shortest path length: {metrics['shortest_path_length']:.3f}")
            print(f"\n🎯 CIRCUITOUS SCORE: {metrics['circuitous_score']:.3f}")

            if metrics['circuitous_score'] > 1.2:
                print("   → HIGH circuitousness (scattered topics)")
            elif metrics['circuitous_score'] > 1.05:
                print("   → MODERATE circuitousness")
            else:
                print("   → LOW circuitousness (direct flow)")

            results.append({
                'file': filename,
                'cik': extracted['cik'],
                'year': extracted['year'],
                'word_count': extracted['word_count'],
                'num_chunks': metrics['num_chunks'],
                'vocab_coverage': vectorization['coverage_percent'],
                'circuitous_score': metrics['circuitous_score']
            })

        except Exception as e:
            print(f"✗ Error: {e}")

    # Summary
    if results:
        print("\n" + "="*60)
        print("SUMMARY STATISTICS")
        print("="*60)
        scores = [r['circuitous_score'] for r in results]
        coverages = [r['vocab_coverage'] for r in results]

        print(f"Files successfully processed: {len(results)}")
        print(f"\nCircuitousness Scores:")
        print(f"  Mean: {np.mean(scores):.3f}")
        print(f"  Median: {np.median(scores):.3f}")
        print(f"  Std Dev: {np.std(scores):.3f}")
        print(f"  Min: {np.min(scores):.3f}")
        print(f"  Max: {np.max(scores):.3f}")

        print(f"\nVocabulary Coverage:")
        print(f"  Mean: {np.mean(coverages):.1f}%")
        print(f"  Min: {np.min(coverages):.1f}%")
        print(f"  Max: {np.max(coverages):.1f}%")

        print("\nIndividual Results:")
        for r in results:
            print(f"  {r['file']}: score={r['circuitous_score']:.3f}, "
                  f"coverage={r['vocab_coverage']:.1f}%, "
                  f"chunks={r['num_chunks']}")

    return results


def main():
    """Main entry point."""
    print("="*60)
    print("GloVe-Based Circuitousness Analysis Test")
    print("="*60)

    # Option 1: Download small GloVe (recommended for testing)
    print("\nOption 1: Use smaller GloVe model (glove.6B.300d)")
    print("  - Vocabulary: 400k words")
    print("  - Size: ~1 GB")
    print("  - Good for testing and most use cases")
    print("")
    print("Option 2: Use full GloVe model (glove.840B.300d)")
    print("  - Vocabulary: 2.2M words")
    print("  - Size: ~5.5 GB")
    print("  - Best accuracy for research")
    print("")

    choice = input("Choose option (1 or 2) [default: 1]: ").strip() or "1"

    if choice == "1":
        glove_path = download_small_glove()
    else:
        glove_path = "embeddings/glove.840B.300d.txt"
        if not os.path.exists(glove_path):
            print(f"\n✗ Full GloVe embeddings not found: {glove_path}")
            print("\nPlease download manually:")
            print("1. Visit: https://nlp.stanford.edu/projects/glove/")
            print("2. Download: glove.840B.300d.zip")
            print("3. Extract to: circuitous/embeddings/")
            print("\nOr run: bash download_glove.sh")
            return

    # Get test files
    data_dir = 'data_10k_2020'
    import glob
    all_files = sorted(glob.glob(os.path.join(data_dir, '*.json')))

    if not all_files:
        print(f"\n✗ No 10-K files found in {data_dir}")
        return

    # Test on first 3 files
    test_files = all_files[:3]

    print(f"\nFound {len(all_files):,} total files")
    print(f"Will test on first {len(test_files)} files")

    # Run test
    results = test_with_glove(glove_path, test_files)

    print("\n" + "="*60)
    print("✓ Test Complete!")
    print("="*60)
    print("\nNext steps:")
    print("1. Review the results above")
    print("2. Run full batch processing with: python main.py")
    print("3. Or use Jupyter notebook for interactive analysis")


if __name__ == '__main__':
    main()
