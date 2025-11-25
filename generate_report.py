"""Generate comprehensive analysis report with visualizations"""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Set style
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (14, 10)

# Load results
df = pd.read_csv('results/circuitous_scores_2020.csv')
df_success = df[df['success'] == True].copy()

print("Generating comprehensive analysis report...")

# Create figure with subplots
fig = plt.figure(figsize=(16, 12))
gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)

# 1. Distribution of Circuitous Scores
ax1 = fig.add_subplot(gs[0, :2])
ax1.hist(df_success['circuitous_score'], bins=50, color='steelblue', alpha=0.7, edgecolor='black')
ax1.axvline(df_success['circuitous_score'].mean(), color='red', linestyle='--',
            linewidth=2, label=f"Mean: {df_success['circuitous_score'].mean():.3f}")
ax1.axvline(df_success['circuitous_score'].median(), color='orange', linestyle='--',
            linewidth=2, label=f"Median: {df_success['circuitous_score'].median():.3f}")
ax1.set_xlabel('Circuitous Score', fontsize=12)
ax1.set_ylabel('Frequency', fontsize=12)
ax1.set_title('Distribution of Circuitousness Scores (N=5,880)', fontsize=14, fontweight='bold')
ax1.legend()
ax1.grid(True, alpha=0.3)

# 2. Box plot
ax2 = fig.add_subplot(gs[0, 2])
box = ax2.boxplot(df_success['circuitous_score'], vert=True, patch_artist=True)
box['boxes'][0].set_facecolor('lightblue')
ax2.set_ylabel('Circuitous Score', fontsize=12)
ax2.set_title('Box Plot', fontsize=12, fontweight='bold')
ax2.grid(True, alpha=0.3, axis='y')

# 3. Vocabulary Coverage Distribution
ax3 = fig.add_subplot(gs[1, 0])
ax3.hist(df_success['vocab_coverage'], bins=40, color='green', alpha=0.7, edgecolor='black')
ax3.axvline(df_success['vocab_coverage'].mean(), color='red', linestyle='--',
            linewidth=2, label=f"Mean: {df_success['vocab_coverage'].mean():.1f}%")
ax3.set_xlabel('Vocabulary Coverage (%)', fontsize=12)
ax3.set_ylabel('Frequency', fontsize=12)
ax3.set_title('GloVe Vocabulary Coverage', fontsize=12, fontweight='bold')
ax3.legend()
ax3.grid(True, alpha=0.3)

# 4. Score vs Document Length
ax4 = fig.add_subplot(gs[1, 1])
scatter = ax4.scatter(df_success['word_count'], df_success['circuitous_score'],
                     alpha=0.3, s=20, c='purple')
ax4.set_xlabel('Word Count', fontsize=12)
ax4.set_ylabel('Circuitous Score', fontsize=12)
ax4.set_title('Score vs Document Length', fontsize=12, fontweight='bold')
ax4.grid(True, alpha=0.3)

# Add correlation
corr = df_success['word_count'].corr(df_success['circuitous_score'])
ax4.text(0.05, 0.95, f'Correlation: {corr:.3f}',
         transform=ax4.transAxes, fontsize=11,
         bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
         verticalalignment='top')

# 5. Score vs Number of Chunks
ax5 = fig.add_subplot(gs[1, 2])
ax5.scatter(df_success['num_chunks'], df_success['circuitous_score'],
           alpha=0.3, s=20, c='orange')
ax5.set_xlabel('Number of Chunks', fontsize=12)
ax5.set_ylabel('Circuitous Score', fontsize=12)
ax5.set_title('Score vs Number of Chunks', fontsize=12, fontweight='bold')
ax5.grid(True, alpha=0.3)

# Add correlation
corr2 = df_success['num_chunks'].corr(df_success['circuitous_score'])
ax5.text(0.05, 0.95, f'Correlation: {corr2:.3f}',
         transform=ax5.transAxes, fontsize=11,
         bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
         verticalalignment='top')

# 6. Score categories
ax6 = fig.add_subplot(gs[2, 0])
# Categorize scores
df_success['category'] = pd.cut(df_success['circuitous_score'],
                                bins=[0, 1.05, 1.20, 5],
                                labels=['LOW\n(< 1.05)', 'MODERATE\n(1.05-1.20)', 'HIGH\n(> 1.20)'])
category_counts = df_success['category'].value_counts()
ax6.bar(range(len(category_counts)), category_counts.values,
       color=['green', 'orange', 'red'], alpha=0.7, edgecolor='black')
ax6.set_xticks(range(len(category_counts)))
ax6.set_xticklabels(category_counts.index, fontsize=11)
ax6.set_ylabel('Count', fontsize=12)
ax6.set_title('Circuitousness Categories', fontsize=12, fontweight='bold')
ax6.grid(True, alpha=0.3, axis='y')

# Add percentages
for i, (cat, count) in enumerate(category_counts.items()):
    pct = count / len(df_success) * 100
    ax6.text(i, count, f'{count}\n({pct:.1f}%)',
            ha='center', va='bottom', fontsize=10, fontweight='bold')

# 7. Document length distribution
ax7 = fig.add_subplot(gs[2, 1])
ax7.hist(df_success['word_count'], bins=50, color='teal', alpha=0.7, edgecolor='black')
ax7.axvline(df_success['word_count'].mean(), color='red', linestyle='--',
           linewidth=2, label=f"Mean: {df_success['word_count'].mean():.0f}")
ax7.axvline(df_success['word_count'].median(), color='orange', linestyle='--',
           linewidth=2, label=f"Median: {df_success['word_count'].median():.0f}")
ax7.set_xlabel('Word Count', fontsize=12)
ax7.set_ylabel('Frequency', fontsize=12)
ax7.set_title('MD&A Length Distribution', fontsize=12, fontweight='bold')
ax7.legend()
ax7.grid(True, alpha=0.3)

# 8. Summary statistics table
ax8 = fig.add_subplot(gs[2, 2])
ax8.axis('off')

summary_data = [
    ['Metric', 'Value'],
    ['', ''],
    ['Total Files', f'{len(df):,}'],
    ['Successful', f'{len(df_success):,}'],
    ['Success Rate', f'{len(df_success)/len(df)*100:.1f}%'],
    ['', ''],
    ['Mean Score', f'{df_success["circuitous_score"].mean():.3f}'],
    ['Median Score', f'{df_success["circuitous_score"].median():.3f}'],
    ['Std Dev', f'{df_success["circuitous_score"].std():.3f}'],
    ['', ''],
    ['Mean Coverage', f'{df_success["vocab_coverage"].mean():.1f}%'],
    ['Mean Words', f'{df_success["word_count"].mean():.0f}'],
]

table = ax8.table(cellText=summary_data, cellLoc='left',
                 loc='center', bbox=[0, 0, 1, 1])
table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1, 2)

# Style header row
for i in range(2):
    table[(0, i)].set_facecolor('#4CAF50')
    table[(0, i)].set_text_props(weight='bold', color='white')

ax8.set_title('Summary Statistics', fontsize=12, fontweight='bold', pad=20)

# Main title
fig.suptitle('Circuitousness Analysis - 2020 10-K Filings\nGuest & Yan (2022) Replication',
            fontsize=16, fontweight='bold', y=0.995)

# Save
plt.savefig('results/circuitous_analysis_report.png', dpi=300, bbox_inches='tight')
print("✓ Report saved: results/circuitous_analysis_report.png")

# Generate text summary
with open('results/analysis_summary.txt', 'w') as f:
    f.write("="*70 + "\n")
    f.write("CIRCUITOUSNESS ANALYSIS - FINAL REPORT\n")
    f.write("Guest & Yan (2022) Replication\n")
    f.write("="*70 + "\n\n")

    f.write("PROCESSING SUMMARY\n")
    f.write("-"*70 + "\n")
    f.write(f"Total 10-K files processed: {len(df):,}\n")
    f.write(f"Successful analyses: {len(df_success):,}\n")
    f.write(f"Failed analyses: {len(df) - len(df_success):,}\n")
    f.write(f"Success rate: {len(df_success)/len(df)*100:.1f}%\n\n")

    f.write("CIRCUITOUS SCORE STATISTICS\n")
    f.write("-"*70 + "\n")
    f.write(f"Mean: {df_success['circuitous_score'].mean():.4f}\n")
    f.write(f"Median: {df_success['circuitous_score'].median():.4f}\n")
    f.write(f"Std Dev: {df_success['circuitous_score'].std():.4f}\n")
    f.write(f"Min: {df_success['circuitous_score'].min():.4f}\n")
    f.write(f"Max: {df_success['circuitous_score'].max():.4f}\n")
    f.write(f"25th percentile: {df_success['circuitous_score'].quantile(0.25):.4f}\n")
    f.write(f"75th percentile: {df_success['circuitous_score'].quantile(0.75):.4f}\n\n")

    f.write("INTERPRETATION\n")
    f.write("-"*70 + "\n")
    low_count = (df_success['circuitous_score'] < 1.05).sum()
    mod_count = ((df_success['circuitous_score'] >= 1.05) &
                 (df_success['circuitous_score'] <= 1.20)).sum()
    high_count = (df_success['circuitous_score'] > 1.20).sum()

    f.write(f"LOW circuitousness (< 1.05): {low_count:,} ({low_count/len(df_success)*100:.1f}%)\n")
    f.write(f"MODERATE circuitousness (1.05-1.20): {mod_count:,} ({mod_count/len(df_success)*100:.1f}%)\n")
    f.write(f"HIGH circuitousness (> 1.20): {high_count:,} ({high_count/len(df_success)*100:.1f}%)\n\n")

    f.write("VOCABULARY COVERAGE\n")
    f.write("-"*70 + "\n")
    f.write(f"Mean coverage: {df_success['vocab_coverage'].mean():.2f}%\n")
    f.write(f"Median coverage: {df_success['vocab_coverage'].median():.2f}%\n")
    f.write(f"Min coverage: {df_success['vocab_coverage'].min():.2f}%\n")
    f.write(f"Max coverage: {df_success['vocab_coverage'].max():.2f}%\n\n")

    f.write("DOCUMENT CHARACTERISTICS\n")
    f.write("-"*70 + "\n")
    f.write(f"Mean word count: {df_success['word_count'].mean():.0f}\n")
    f.write(f"Median word count: {df_success['word_count'].median():.0f}\n")
    f.write(f"Mean number of chunks: {df_success['num_chunks'].mean():.1f}\n")
    f.write(f"Median number of chunks: {df_success['num_chunks'].median():.0f}\n\n")

    f.write("TOP 10 MOST CIRCUITOUS FILINGS\n")
    f.write("-"*70 + "\n")
    top10 = df_success.nlargest(10, 'circuitous_score')[['cik', 'circuitous_score', 'num_chunks']]
    f.write(top10.to_string(index=False))
    f.write("\n\n")

    f.write("TOP 10 LEAST CIRCUITOUS FILINGS\n")
    f.write("-"*70 + "\n")
    bottom10 = df_success.nsmallest(10, 'circuitous_score')[['cik', 'circuitous_score', 'num_chunks']]
    f.write(bottom10.to_string(index=False))
    f.write("\n\n")

    f.write("="*70 + "\n")
    f.write("Analysis completed successfully\n")
    f.write("Results saved to: results/circuitous_scores_2020.csv\n")
    f.write("="*70 + "\n")

print("✓ Summary saved: results/analysis_summary.txt")
print("\n✓ All reports generated successfully!")
