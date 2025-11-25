"""
Main Pipeline for Circuitousness Analysis

Complete pipeline to process 10-K filings and calculate circuitousness scores.
"""

import os
import sys
import argparse
import pandas as pd
from pathlib import Path
from tqdm import tqdm
import json

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from text_extractor import TextExtractor
from chunker import TextChunker
from vectorizer import GloVeVectorizer
from path_calculator import PathCalculator


class CircuitousnessAnalyzer:
    """Complete analysis pipeline for calculating circuitousness scores."""

    def __init__(self, glove_path: str, chunk_size: int = 250):
        """
        Initialize the analyzer.

        Args:
            glove_path: Path to GloVe embeddings file
            chunk_size: Target words per chunk (default: 250)
        """
        print("Initializing Circuitousness Analyzer...")
        self.extractor = TextExtractor()
        self.chunker = TextChunker(chunk_size=chunk_size)
        self.vectorizer = GloVeVectorizer(glove_path=glove_path, embedding_dim=300)
        self.calculator = PathCalculator()
        print("✓ Analyzer ready\n")

    def analyze_single_file(self, filepath: str) -> dict:
        """
        Analyze a single 10-K file.

        Args:
            filepath: Path to 10-K JSON file

        Returns:
            Dictionary with analysis results
        """
        result = {
            'filepath': filepath,
            'cik': None,
            'year': None,
            'success': False,
            'error': None
        }

        try:
            # Step 1: Extract and clean MD&A text
            extracted = self.extractor.extract_and_clean(filepath)
            if not extracted:
                result['error'] = 'Failed to extract MD&A'
                return result

            result['cik'] = extracted['cik']
            result['year'] = extracted['year']
            result['word_count'] = extracted['word_count']

            # Step 2: Chunk text
            chunks = self.chunker.chunk_text(extracted['cleaned_text'])
            if len(chunks) < 2:
                result['error'] = 'Too few chunks'
                return result

            result['num_chunks'] = len(chunks)

            # Step 3: Vectorize chunks
            vectorization = self.vectorizer.vectorize_with_coverage(chunks)
            vectors = vectorization['vectors']

            result['vocab_coverage'] = vectorization['coverage_percent']

            # Step 4: Calculate circuitousness
            path_metrics = self.calculator.calculate_circuitous_score(vectors)

            result.update(path_metrics)
            result['success'] = True

        except Exception as e:
            result['error'] = str(e)

        return result

    def analyze_directory(self, data_dir: str, output_file: str,
                          limit: int = None, save_interval: int = 50) -> pd.DataFrame:
        """
        Analyze all 10-K files in a directory.

        Args:
            data_dir: Directory containing 10-K JSON files
            output_file: Path to save results CSV
            limit: Maximum number of files to process (None = all)
            save_interval: Save results every N files

        Returns:
            DataFrame with results
        """
        # Get all JSON files
        json_files = sorted(Path(data_dir).glob('*.json'))

        if limit:
            json_files = json_files[:limit]

        print(f"Found {len(json_files)} files to process")
        print(f"Results will be saved to: {output_file}\n")

        results = []
        successful = 0
        failed = 0

        # Process files with progress bar
        for idx, filepath in enumerate(tqdm(json_files, desc="Processing 10-K files")):
            result = self.analyze_single_file(str(filepath))

            results.append(result)

            if result['success']:
                successful += 1
            else:
                failed += 1

            # Save intermediate results
            if (idx + 1) % save_interval == 0:
                df = pd.DataFrame(results)
                df.to_csv(output_file, index=False)
                tqdm.write(f"  Saved {len(results)} results ({successful} successful, {failed} failed)")

        # Save final results
        df = pd.DataFrame(results)
        df.to_csv(output_file, index=False)

        print(f"\n{'='*60}")
        print(f"Analysis Complete!")
        print(f"{'='*60}")
        print(f"Total files processed: {len(results)}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Success rate: {successful/len(results)*100:.1f}%")
        print(f"\nResults saved to: {output_file}")

        # Print summary statistics
        if successful > 0:
            successful_df = df[df['success'] == True]
            print(f"\nCircuitousness Score Statistics:")
            print(f"  Mean: {successful_df['circuitous_score'].mean():.3f}")
            print(f"  Median: {successful_df['circuitous_score'].median():.3f}")
            print(f"  Std Dev: {successful_df['circuitous_score'].std():.3f}")
            print(f"  Min: {successful_df['circuitous_score'].min():.3f}")
            print(f"  Max: {successful_df['circuitous_score'].max():.3f}")

        return df


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Calculate circuitousness scores for 10-K filings'
    )
    parser.add_argument(
        '--data_dir',
        type=str,
        default='data_10k_2020',
        help='Directory containing 10-K JSON files'
    )
    parser.add_argument(
        '--glove_path',
        type=str,
        default='embeddings/glove.840B.300d.txt',
        help='Path to GloVe embeddings file'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='results/circuitous_scores_2020.csv',
        help='Output CSV file path'
    )
    parser.add_argument(
        '--chunk_size',
        type=int,
        default=250,
        help='Target words per chunk (default: 250)'
    )
    parser.add_argument(
        '--limit',
        type=int,
        default=None,
        help='Maximum number of files to process (default: all)'
    )

    args = parser.parse_args()

    # Validate paths
    if not os.path.exists(args.data_dir):
        print(f"Error: Data directory not found: {args.data_dir}")
        sys.exit(1)

    if not os.path.exists(args.glove_path):
        print(f"Error: GloVe embeddings not found: {args.glove_path}")
        print("\nPlease download GloVe embeddings:")
        print("1. Visit: https://nlp.stanford.edu/projects/glove/")
        print("2. Download: glove.840B.300d.zip (2.03 GB)")
        print("3. Extract to: circuitous/embeddings/")
        sys.exit(1)

    # Create output directory
    os.makedirs(os.path.dirname(args.output), exist_ok=True)

    # Run analysis
    analyzer = CircuitousnessAnalyzer(
        glove_path=args.glove_path,
        chunk_size=args.chunk_size
    )

    results_df = analyzer.analyze_directory(
        data_dir=args.data_dir,
        output_file=args.output,
        limit=args.limit
    )

    print(f"\n✓ Analysis complete!")


if __name__ == '__main__':
    main()
