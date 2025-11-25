"""
Reprocess Failed Cases

Use improved extractor to retry failed files.
"""

import pandas as pd
import sys
sys.path.insert(0, 'src')

from text_extractor_improved import ImprovedTextExtractor
from chunker import TextChunker
from vectorizer import GloVeVectorizer
from path_calculator import PathCalculator

print("Initializing components...")
extractor = ImprovedTextExtractor()
chunker = TextChunker(chunk_size=250)
vectorizer = GloVeVectorizer(glove_path='embeddings/glove.6B.300d.txt', embedding_dim=300)
calculator = PathCalculator()
print("✓ Ready\n")

# Load original results
df = pd.read_csv('results/circuitous_scores_2020.csv')
df_failed = df[df['success'] == False].copy()

print(f"Found {len(df_failed)} failed cases")
print(f"Attempting to reprocess...\n")

recovered = 0
still_failed = 0

for idx, row in df_failed.iterrows():
    filepath = row['filepath']

    try:
        # Try improved extraction
        extracted = extractor.extract_and_clean(filepath)

        if not extracted:
            still_failed += 1
            continue

        # Process successfully
        chunks = chunker.chunk_text(extracted['cleaned_text'])
        if len(chunks) < 2:
            still_failed += 1
            continue

        vectorization = vectorizer.vectorize_with_coverage(chunks)
        vectors = vectorization['vectors']

        path_metrics = calculator.calculate_circuitous_score(vectors)

        # Update the row in dataframe
        df.loc[idx, 'success'] = True
        df.loc[idx, 'error'] = None
        df.loc[idx, 'cik'] = extracted['cik']
        df.loc[idx, 'year'] = extracted['year']
        df.loc[idx, 'word_count'] = extracted['word_count']
        df.loc[idx, 'num_chunks'] = path_metrics['num_chunks']
        df.loc[idx, 'vocab_coverage'] = vectorization['coverage_percent']
        df.loc[idx, 'actual_path_length'] = path_metrics['actual_path_length']
        df.loc[idx, 'shortest_path_length'] = path_metrics['shortest_path_length']
        df.loc[idx, 'circuitous_score'] = path_metrics['circuitous_score']

        recovered += 1

        if recovered % 50 == 0:
            print(f"Recovered {recovered} files...")

    except Exception as e:
        still_failed += 1

print(f"\n{'='*70}")
print("RECOVERY RESULTS")
print('='*70)
print(f"Successfully recovered: {recovered}")
print(f"Still failed: {still_failed}")
print(f"Recovery rate: {recovered/len(df_failed)*100:.1f}%")
print(f"\nNew success rate: {(len(df[df['success']==True]))/len(df)*100:.1f}%")

# Save updated results
df.to_csv('results/circuitous_scores_2020_recovered.csv', index=False)
print(f"\n✓ Updated results saved to: results/circuitous_scores_2020_recovered.csv")
