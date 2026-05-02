# Academic Literature Search System (大模型文献检索系统)

基于大模型的学术文献检索与分析系统，支持多数据源检索、智能关键词扩展、规范引用格式生成等功能。

## 功能特性

- **智能文献检索**: 支持 OpenAlex、arXiv 等多个学术数据库
- **关键词扩展**: 基于大模型自动分析并扩展检索关键词
- **引用信息获取**: 自动获取文献引用数、发表信息等元数据
- **CCF 等级识别**: 自动识别会议/期刊的 CCF 等级
- **规范化输出**: 生成符合 GB/T 7714-2015 标准的参考文献格式
- **友好的 Web 界面**: 基于 Streamlit 的可视化操作界面

## 系统要求

- Python 3.10+
- API Key (支持 OpenAI API 或其他 OpenAI 兼容 API)

## 安装步骤

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd article_search
```

### 2. 创建虚拟环境

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate  # Windows
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置 API

复制 `.env.example` 为 `.env`，并配置你的 API 信息：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
# OpenAI API 配置
API_BASE_URL=https://api.openai.com/v1
API_KEY=your-api-key-here
API_MODEL=gpt-4o-mini
API_TYPE=openai

# 或者使用其他 OpenAI 兼容 API (如硅基流动等)
# API_BASE_URL=https://api.siliconflow.cn/v1
# API_KEY=your-siliconflow-key
# API_MODEL=your-model-name
```

### 5. 运行应用

```bash
streamlit run app.py
```

应用将在浏览器中打开 (通常 http://localhost:8501)。

## 项目结构

```
article_search/
├── app.py                      # Streamlit Web 应用主入口
├── config.py                   # 系统配置
├── llm_api.py                  # LLM API 调用封装
├── advanced_rag.py             # 高级 RAG 检索链
├── literature_workflow.py       # 文献检索工作流
├── literature_downloader.py    # 文献下载模块
├── document_processor.py        # 文档处理模块
├── web_search.py               # 网络搜索模块
├── citation_checker.py         # 引用检查模块
├── rag_chain.py                # 基础 RAG 链
├── requirements.txt            # 依赖列表
├── .env.example               # 环境变量示例
├── .gitignore                 # Git 忽略规则
├── documents/                 # 文档目录 (用于本地文献检索)
├── chroma_db/                  # 向量数据库目录
└── literature/                 # 下载的文献目录
```

## 使用说明

### 基本检索

1. 在左侧输入研究主题或关键词
2. 设置时间范围、文献来源等筛选条件
3. 点击"开始检索"获取结果

### 高级功能

- **关键词扩展**: 系统自动分析检索需求，生成中英文关键词
- **多源检索**: 同时从 OpenAlex 和 arXiv 检索文献
- **引用统计**: 自动获取文献被引次数
- **CCF 识别**: 自动标注 CCF 等级

### 本地文献检索 (可选)

1. 将 PDF 文献放入 `documents/` 目录
2. 点击"构建向量数据库"按钮
3. 即可进行基于本地文献的 RAG 检索

## API 支持

系统支持多种 LLM API：

### OpenAI API

```env
API_TYPE=openai
API_BASE_URL=https://api.openai.com/v1
API_KEY=your-openai-api-key
API_MODEL=gpt-4o-mini
```

### 硅基流动 API

```env
API_TYPE=openai
API_BASE_URL=https://api.siliconflow.cn/v1
API_KEY=your-siliconflow-key
API_MODEL=Qwen/Qwen2.5-7B-Instruct
```

### Claude API

```env
API_TYPE=claude
API_KEY=your-anthropic-api-key
API_MODEL=claude-sonnet-4-20250514
```

### 其他 OpenAI 兼容 API

```env
API_TYPE=openai
API_BASE_URL=your-api-base-url
API_KEY=your-api-key
API_MODEL=your-model-name
```

## 配置说明

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| API_BASE_URL | https://api.openai.com/v1 | API 基础地址 |
| API_KEY | - | API 密钥 |
| API_MODEL | gpt-4o-mini | 模型名称 |
| API_TYPE | openai | API 类型 |
| MAX_NEW_TOKENS | 4096 | 最大生成 Token 数 |
| TEMPERATURE | 0.1 | 生成温度参数 |
| VECTOR_DB_PATH | ./chroma_db | 向量数据库路径 |
| EMBEDDING_MODEL | all-MiniLM-L6-v2 | 嵌入模型名称 |

## 注意事项

1. **API 密钥安全**: 请勿将 `.env` 文件提交到 GitHub
2. **模型选择**: 建议使用支持较长上下文的模型以获得更好的检索效果
3. **首次运行**: 首次运行时会下载嵌入模型，请确保网络连接正常
4. **文献下载**: 文献下载需要学术资源访问权限

## 依赖说明

主要依赖：

- `langchain` & `langchain-community`: RAG 框架
- `chromadb`: 向量数据库
- `streamlit`: Web 界面
- `openai` / `anthropic`: LLM API 客户端
- `sentence-transformers`: 文本嵌入
- `arxiv`: arXiv 论文获取
- `requests` & `beautifulsoup4`: 网络请求与解析

## License

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
