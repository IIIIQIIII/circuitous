"""Quick analysis of partial results"""
import pandas as pd
import numpy as np

# Load partial results
df = pd.read_csv('results/circuitous_scores_2020.csv')

# Filter successful analyses
df_success = df[df['success'] == True].copy()

print('='*60)
print('PARTIAL RESULTS ANALYSIS')
print('='*60)
print(f'Total files processed: {len(df):,}')
print(f'Successful analyses: {len(df_success):,}')
print(f'Failed analyses: {len(df[df["success"] == False]):,}')
print(f'Success rate: {len(df_success)/len(df)*100:.1f}%')

print('\n' + '='*60)
print('CIRCUITOUS SCORE STATISTICS')
print('='*60)
stats = df_success['circuitous_score'].describe()
print(stats.to_string())

print('\n' + '='*60)
print('VOCABULARY COVERAGE STATISTICS')
print('='*60)
cov_stats = df_success['vocab_coverage'].describe()
print(cov_stats.to_string())

print('\n' + '='*60)
print('TOP 10 MOST CIRCUITOUS FILINGS')
print('='*60)
top10 = df_success.nlargest(10, 'circuitous_score')[['cik', 'circuitous_score', 'num_chunks', 'vocab_coverage']]
print(top10.to_string(index=False))

print('\n' + '='*60)
print('TOP 10 LEAST CIRCUITOUS FILINGS')
print('='*60)
bottom10 = df_success.nsmallest(10, 'circuitous_score')[['cik', 'circuitous_score', 'num_chunks', 'vocab_coverage']]
print(bottom10.to_string(index=False))

print('\n' + '='*60)
print('DOCUMENT LENGTH STATISTICS')
print('='*60)
print(f"Mean word count: {df_success['word_count'].mean():.0f}")
print(f"Median word count: {df_success['word_count'].median():.0f}")
print(f"Mean chunks: {df_success['num_chunks'].mean():.1f}")
print(f"Median chunks: {df_success['num_chunks'].median():.0f}")
