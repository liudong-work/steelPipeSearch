"""FastAPI 入口"""
import json
import shutil
from pathlib import Path
from typing import List
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, StreamingResponse, FileResponse
from pydantic import BaseModel

from config import settings
from database.init_data import seed_data
from agent.core import chat, get_agent
from knowledge.loader import load_documents, split_documents
from knowledge.vectorstore import add_documents, get_vectorstore

STATIC_DIR = Path("static")


@asynccontextmanager
async def lifespan(application):
    seed_data()
    yield


app = FastAPI(title="钢管搜索智能体", version="1.0.0", lifespan=lifespan)


# ── 请求/响应模型 ─────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str
    chat_history: list = []


class ChatResponse(BaseModel):
    answer: str
    steps: list = []


# ── 聊天接口 ─────────────────────────────────────────────
@app.post("/api/chat", response_model=ChatResponse)
async def api_chat(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="消息不能为空")
    try:
        result = await chat(req.message, req.chat_history)
        return ChatResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {e}")


# ── 流式聊天接口 ─────────────────────────────────────────
@app.post("/api/chat/stream")
async def api_chat_stream(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="消息不能为空")

    async def event_generator():
        from langchain_core.messages import HumanMessage, AIMessage
        agent = get_agent()
        messages = []
        if req.chat_history:
            for item in req.chat_history:
                if isinstance(item, dict):
                    role = item.get("role", "")
                    content = item.get("content", "")
                    if role == "user":
                        messages.append(HumanMessage(content=content))
                    elif role == "assistant":
                        messages.append(AIMessage(content=content))
        messages.append(HumanMessage(content=req.message))
        try:
            async for event in agent.astream_events(
                {"messages": messages},
                version="v2",
            ):
                kind = event["event"]
                if kind == "on_chat_model_stream":
                    content = event["data"]["chunk"].content
                    if content:
                        yield f"data: {json.dumps({'type': 'token', 'content': content}, ensure_ascii=False)}\n\n"
                elif kind == "on_tool_start":
                    tool_name = event.get("name", "")
                    yield f"data: {json.dumps({'type': 'tool_start', 'tool': tool_name}, ensure_ascii=False)}\n\n"
                elif kind == "on_tool_end":
                    tool_name = event.get("name", "")
                    yield f"data: {json.dumps({'type': 'tool_end', 'tool': tool_name}, ensure_ascii=False)}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)}, ensure_ascii=False)}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


# ── 文档上传接口 ─────────────────────────────────────────
@app.post("/api/knowledge/upload")
async def upload_document(files: List[UploadFile] = File(...)):
    docs_dir = Path(settings.KNOWLEDGE_DOCS_DIR)
    docs_dir.mkdir(parents=True, exist_ok=True)

    saved_files = []
    for file in files:
        dest = docs_dir / file.filename
        with open(dest, "wb") as f:
            shutil.copyfileobj(file.file, f)
        saved_files.append(file.filename)

    raw_docs = load_documents()
    chunks = split_documents(raw_docs)
    count = add_documents(chunks)

    return {
        "message": f"成功上传 {len(saved_files)} 个文件，生成 {count} 个知识块。",
        "files": saved_files,
        "chunks": count,
    }


# ── 知识库状态 ────────────────────────────────────────────
@app.get("/api/knowledge/status")
async def knowledge_status():
    docs_dir = Path(settings.KNOWLEDGE_DOCS_DIR)
    files = list(docs_dir.glob("*")) if docs_dir.exists() else []
    doc_files = [f.name for f in files if f.is_file()]

    try:
        vs = get_vectorstore()
        collection = vs._collection
        chunk_count = collection.count()
    except Exception:
        chunk_count = 0

    return {
        "documents": doc_files,
        "document_count": len(doc_files),
        "chunk_count": chunk_count,
    }


# ── SPA 托管（放在所有 API 路由之后） ─────────────────────
if STATIC_DIR.exists() and (STATIC_DIR / "index.html").exists():
    app.mount("/assets", StaticFiles(directory=str(STATIC_DIR / "assets")), name="assets")

    @app.get("/{full_path:path}", response_class=HTMLResponse)
    async def spa_fallback(full_path: str):
        file_path = STATIC_DIR / full_path
        if full_path and file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        return HTMLResponse((STATIC_DIR / "index.html").read_text(encoding="utf-8"))


# ── 启动入口 ─────────────────────────────────────────────
if __name__ == "__main__":
    import os
    import uvicorn
    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
