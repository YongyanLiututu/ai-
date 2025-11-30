# 系统架构说明

## 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Backend                       │
├─────────────────────────────────────────────────────────┤
│  Routers (API层)                                         │
│  ├── auth.py      (认证)                                 │
│  ├── admin.py     (管理员：知识库管理)                    │
│  └── user.py      (用户：文档上传、审理)                  │
├─────────────────────────────────────────────────────────┤
│  Core Modules (核心模块)                                  │
│  ├── pipeline.py  (审理Pipeline总流程)                    │
│  ├── parsing.py   (文档解析)                              │
│  ├── embedding.py (向量表示)                             │
│  ├── retrieval.py (检索：BM25 + FAISS + Rerank)          │
│  ├── rules.py     (规则匹配)                             │
│  ├── agents.py    (多Agent协作)                          │
│  └── fusion.py    (决策融合)                             │
├─────────────────────────────────────────────────────────┤
│  Storage Layer (存储层)                                   │
│  └── storage_utils.py (文件读写：JSON/JSONL)              │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
              ┌───────────────────────┐
              │   Local File Storage   │
              │   (storage/)           │
              └───────────────────────┘
```

## 数据流

### 知识库构建流程

```
管理员上传PDF
    ↓
parsing.py: 解析PDF → 文本
    ↓
parsing.py: 语义切段 → chunks
    ↓
embedding.py: 向量化 → embeddings
    ↓
retrieval.py: 构建BM25索引 + FAISS索引
    ↓
storage_utils.py: 保存到 kb_chunks.jsonl
```

### 文档审理流程

```
用户上传文档
    ↓
parsing.py: 解析 → chunks
    ↓
对每个chunk:
    ├─ retrieval.py: RAG检索（BM25 + FAISS + Rerank）
    ├─ rules.py: 规则匹配
    ├─ agents.py: 多Agent分析
    │   ├─ agent_sensitive (敏感词)
    │   ├─ agent_tech_risk (技术风险)
    │   ├─ agent_policy_align (政策对齐)
    │   ├─ agent_domain (领域规则)
    │   └─ agent_critic (批判性检查)
    └─ fusion.py: 决策融合
    ↓
agent_report: 生成chunk报告
    ↓
pipeline.py: 汇总生成最终报告
    ↓
storage_utils.py: 保存到 reports.jsonl
```

## 模块详解

### 1. parsing.py - 文档解析

**功能**:
- PDF解析（pdfplumber / PyMuPDF）
- QA模板解析
- 语义切段（按段落/句子）

**预留扩展**:
- 可接入Layout模型（Qwen-VL、LayoutLMv3）进行复杂排版解析

### 2. embedding.py - 向量表示

**功能**:
- 使用HuggingFace本地embedding模型
- 文本向量化

**预留扩展**:
- 可替换为领域专用encoder（法规类、医疗类等）

### 3. retrieval.py - 检索模块

**功能**:
- BM25检索（Whoosh）
- FAISS向量检索
- RRF融合
- Rerank（预留LLM rerank）

**流程**:
```
Query → BM25检索 (top 20)
     → FAISS检索 (top 20)
     → RRF融合
     → Rerank (top 5)
     → 返回最终结果
```

### 4. rules.py - 规则匹配

**功能**:
- 关键词匹配
- 正则表达式匹配
- Pattern-LM匹配（基于embedding相似度）

### 5. agents.py - 多Agent协作

**Agent列表**:
1. **agent_sensitive**: 敏感词/规则匹配
2. **agent_tech_risk**: 技术风险分析（端到端）
3. **agent_policy_align**: 政策条款匹配与违规点说明
4. **agent_domain**: 领域规则检查
5. **agent_critic**: 批判性检查（检查幻觉、矛盾、缺漏）
6. **agent_report**: 生成结构化报告

**设计原则**:
- 每个Agent独立分析
- 强制基于evidence判断，不得编造
- 使用ReAct/CoT推理模式

### 6. fusion.py - 决策融合

**融合公式**:
```
final_score = 0.4 * rag_score + 0.4 * agent_score + 0.2 * rule_score
```

**输出**:
- 最终风险等级（high/medium/low）
- 排序后的风险项列表

### 7. pipeline.py - 审理Pipeline

**流程阶段**:
1. parsing: 解析文档
2. retrieval: RAG检索
3. agent_analysis: Agent分析
4. fusion: 决策融合
5. report_generated: 生成报告
6. completed: 完成

**状态更新**:
- 每个阶段更新任务状态（tasks.jsonl）
- 通过SSE实时推送给前端

## 存储结构

```
storage/
├── users.json              # 用户信息
├── rules.json              # 规则配置
├── kb/                     # 知识库
│   ├── pdfs/               # PDF原文件
│   ├── kb_chunks.jsonl     # Chunks数据
│   ├── faiss.index         # FAISS索引
│   └── bm25_index/         # BM25索引目录
├── user_docs/              # 用户文档
│   ├── pdfs/               # 用户上传的PDF
│   └── docs.jsonl          # 文档元数据
└── reviews/                # 审理相关
    ├── tasks.jsonl         # 任务状态
    └── reports.jsonl       # 审理报告
```

## 调优点

### 1. 文档解析准确度
- **位置**: `parsing.py`
- **方法**: 接入Layout模型（Qwen-VL、LayoutLMv3）
- **影响**: 提升复杂排版PDF的解析质量

### 2. 向量表示质量
- **位置**: `embedding.py`
- **方法**: 替换为领域专用模型
- **影响**: 提升检索相关性

### 3. 检索效果
- **位置**: `retrieval.py`
- **调参**:
  - BM25/FAISS权重
  - RRF参数k
  - Rerank策略
- **影响**: 提升检索准确率

### 4. Agent Prompt优化
- **位置**: `agents.py`
- **方法**: 优化各Agent的提示词
- **影响**: 提升分析准确性和推理质量

### 5. 融合权重
- **位置**: `config.py` (FUSION_*_WEIGHT)
- **方法**: 调整RAG/Agent/Rule的权重
- **影响**: 平衡不同决策源的影响

## 扩展方向

1. **多模态支持**: 支持图片、表格的解析和分析
2. **增量更新**: 知识库支持增量更新，无需重建
3. **分布式处理**: 支持大规模文档的并行审理
4. **模型微调**: 针对特定领域微调embedding和LLM模型
5. **A/B测试**: 支持不同策略的A/B测试

