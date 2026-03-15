# 钢管搜索智能体

基于 LLM + RAG + 数据库查询的钢管行业智能助手，支持钢管知识问答、报价查询、库存查询。

## 快速启动

### 1. 配置大模型 API

复制 `.env.example` 为 `.env`，填入你的 API Key：

```bash
cp .env.example .env
```

编辑 `.env` 文件，修改以下配置：

```
LLM_API_KEY=sk-your-real-api-key
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
```

支持所有兼容 OpenAI API 格式的大模型（DeepSeek、通义千问、GPT-4o 等），只需修改上面三项。

### 2. 激活虚拟环境并启动

```bash
source venv/bin/activate
python main.py
```

### 3. 访问

浏览器打开 http://localhost:8000

## 功能

- **钢管知识问答**：上传 PDF/Word/Excel 文档到知识库，支持 RAG 检索问答
- **报价查询**：自然语言查报价（如"108的无缝管多少钱"）
- **库存查询**：自然语言查库存（如"有没有DN200的20#无缝管"）
- **流式输出**：打字机效果实时输出回答
- **文档上传**：通过界面上传知识文档，自动向量化入库

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/chat` | POST | 普通聊天（完整响应） |
| `/api/chat/stream` | POST | 流式聊天（SSE） |
| `/api/knowledge/upload` | POST | 上传知识文档 |
| `/api/knowledge/status` | GET | 知识库状态 |

## 技术栈

Python 3.13 / FastAPI / LangChain + LangGraph / ChromaDB / SQLAlchemy / SQLite
