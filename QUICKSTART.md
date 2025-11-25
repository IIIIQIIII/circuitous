# Quick Start Guide - Circuitousness Analysis

快速开始复刻Guest & Yan (2022)的文本复杂度分析。

## 📋 前置条件

- Docker已安装并运行
- Python 3.8+ (已在Docker容器中配置)
- ~2GB磁盘空间用于GloVe embeddings

## 🚀 快速测试 (5分钟)

### 1. 进入Jupyter环境

访问您之前启动的Jupyter容器:
```
http://127.0.0.1:8888/lab?token=2df42dc4ed277a687ec024257eebdbf3338193f250ea1347
```

### 2. 打开Terminal

在Jupyter Lab中: File → New → Terminal

### 3. 运行测试脚本 (使用Mock Embeddings)

```bash
cd work/circuitous
python test_pipeline.py
```

这将在**不需要下载GloVe**的情况下测试完整管道,使用mock embeddings验证所有模块工作正常。

**预期输出:**
```
============================================================
Testing Circuitousness Pipeline (Mock Embeddings)
============================================================

[1/4] Extracting and cleaning MD&A text...
✓ Extracted MD&A successfully
  CIK: 1000045
  Year: 2020
  Word count: 3,649

[2/4] Chunking text into ~250 word segments...
✓ Created 15 chunks

[3/4] Vectorizing chunks (using mock embeddings)...
✓ Vectorized 15 chunks
  Vector shape: (15, 300)

[4/4] Calculating circuitousness score...
✓ Calculated circuitousness metrics

RESULTS
============================================================
Circuitous score: 1.040
```

## 📊 使用真实GloVe Embeddings (推荐)

### 方法1: 自动下载小型GloVe模型 (推荐用于测试)

```bash
cd work/circuitous
python test_with_small_glove.py
```

选择 Option 1,将自动下载 `glove.6B.300d` (~1GB):
- 词汇量: 400k words
- 适合: 大多数研究用途
- 下载时间: 5-15分钟

### 方法2: 下载完整GloVe模型 (最高准确度)

```bash
cd work/circuitous
bash download_glove.sh
```

下载 `glove.840B.300d` (~5.5GB):
- 词汇量: 2.2M words
- 适合: 发表级研究
- 下载时间: 15-45分钟

## 📈 批量处理所有10-K文件

### 处理前3个文件 (测试)

```bash
python main.py \
  --data_dir data_10k_2020 \
  --glove_path embeddings/glove.6B.300d.txt \
  --output results/test_scores.csv \
  --limit 3
```

### 处理所有文件 (生产环境)

```bash
python main.py \
  --data_dir data_10k_2020 \
  --glove_path embeddings/glove.6B.300d.txt \
  --output results/circuitous_scores_2020.csv
```

**预计时间:** ~6,800个文件约需2-4小时 (取决于CPU性能)

## 📓 交互式分析 (Jupyter Notebook)

1. 在Jupyter Lab中打开: `work/circuitous/notebooks/circuitous_analysis.ipynb`

2. 运行所有cells,逐步查看:
   - 文本提取效果
   - Chunking策略
   - 向量化覆盖率
   - 路径计算过程
   - 统计分析和可视化

## 📁 输出结果

处理完成后,查看 `results/circuitous_scores_2020.csv`:

```csv
cik,year,word_count,num_chunks,vocab_coverage,circuitous_score,actual_path_length,shortest_path_length
1000045,2020,3649,15,87.3,1.040,344.133,330.911
1000209,2020,10736,43,89.1,1.043,1032.475,989.938
...
```

**字段说明:**
- `circuitous_score`: 核心指标 (actual/shortest path)
- `vocab_coverage`: GloVe词汇覆盖率 (%)
- `num_chunks`: 文本分块数量
- `actual_path_length`: 实际语义路径长度
- `shortest_path_length`: 最短可能路径长度

## 📊 结果解读

**Circuitous Score 含义:**
- **1.0 - 1.05**: LOW - 文档逻辑直接,主题连贯
- **1.05 - 1.20**: MODERATE - 存在一定程度的主题跳跃
- **> 1.20**: HIGH - 文档高度迂回,主题分散

**典型值范围** (基于原论文):
- 中位数: ~1.15
- 均值: ~1.18
- 标准差: ~0.10

## 🔧 故障排除

### 问题1: 内存不足
```bash
# 分批处理
python main.py --limit 100  # 每次处理100个
```

### 问题2: GloVe加载慢
```bash
# 使用小型模型
python test_with_small_glove.py  # Option 1
```

### 问题3: TSP计算慢
编辑 `src/path_calculator.py:106`:
```python
if len(vectors) <= 10:  # 减小到8或6
```

## 📚 下一步

1. **统计分析**: 使用pandas分析结果CSV
2. **回归模型**: 将circuitous score与财务数据合并
3. **跨年比较**: 如果有多年数据,分析趋势
4. **行业分析**: 按行业分组比较复杂度

## 💡 提示

- **首次运行**: 使用`test_pipeline.py`验证环境
- **正式分析**: 使用真实GloVe embeddings
- **大规模处理**: 考虑并行处理多个文件
- **结果检查**: 留意vocab_coverage < 80%的文件

## 📖 参考文献

Guest, N. M., & Yan, J. (2022). The Fast and the Circuitous.
*Journal of Accounting Research*, 60(1), 3-48.
