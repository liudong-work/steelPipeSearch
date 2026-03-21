"""FastAPI 入口"""
import json
import shutil
from pathlib import Path
from typing import List
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, StreamingResponse, FileResponse
from pydantic import BaseModel

from config import settings
from database.init_data import seed_data
from agent.core import chat, get_agent
from knowledge.loader import load_documents, split_documents
from knowledge.vectorstore import add_documents, get_vectorstore
from quotation.parser import parse_and_search
from tools.stock_query import inventory_search
from tools.price_query import price_query_first
from database.connection import SessionLocal
from database.models import Inventory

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


# ── 报价单解析（图片/手写/文档 → 识别并查价）────────────────
@app.post("/api/quotation/parse")
async def api_quotation_parse(
    text: str = Form(default=""),
    image: UploadFile = File(default=None),
):
    """上传图片或粘贴文字，识别询价项并查价，返回可编辑的报价单行。"""
    if not image and not (text and text.strip()):
        raise HTTPException(status_code=400, detail="请上传图片或输入/粘贴文字内容")
    image_bytes = None
    mime = "image/jpeg"
    if image and image.file:
        image_bytes = await image.read()
        mime = image.content_type or "image/jpeg"
        if not mime.startswith("image/"):
            mime = "image/jpeg"
    try:
        result = await parse_and_search(image_bytes=image_bytes, text=text.strip() or None, mime=mime)
        return {"items": result["items"], "source": result["source"], "message": result.get("message")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"解析失败: {e}")


# ── 库存查询（结构化，供勾选后生成报价单）────────────────────
@app.get("/api/inventory/search")
async def api_inventory_search(
    product_name: str = "",
    material: str = "",
    manufacturer: str = "",
    warehouse: str = "",
    outer_diameter: float = 0,
    wall_thickness: float = 0,
    limit: int = 50,
):
    """库存搜索，返回可勾选列表。"""
    rows = inventory_search(
        product_name=product_name or None,
        material=material or None,
        manufacturer=manufacturer or None,
        warehouse=warehouse or None,
        outer_diameter=outer_diameter or 0,
        wall_thickness=wall_thickness or 0,
        limit=min(limit, 100),
    )
    return {"items": rows}


class QuotationFromInventoryRequest(BaseModel):
    inventory_ids: List[int]


@app.post("/api/quotation/from-inventory")
async def api_quotation_from_inventory(req: QuotationFromInventoryRequest):
    """根据选中的库存 id 列表，查价并生成报价单行。"""
    if not req.inventory_ids:
        return {"items": []}
    db = SessionLocal()
    try:
        rows = db.query(Inventory).filter(Inventory.id.in_(req.inventory_ids)).all()
    finally:
        db.close()
    items = []
    for i, inv in enumerate(rows):
        price_row = price_query_first(
            product_name=inv.product_name or "",
            outer_diameter=inv.outer_diameter or 0,
            wall_thickness=inv.wall_thickness or 0,
            material=inv.material or "",
            manufacturer=inv.manufacturer or None,
        )
        unit_price = price_row.get("单价(元)") if price_row else None
        spec = inv.specification or ""
        # 数量：优先用重量(吨)，否则 数量(支)+支
        if inv.weight is not None and inv.weight > 0:
            qty_str = f"{inv.weight}吨"
            qty_num = float(inv.weight)
        else:
            qty_num = float(inv.quantity or 0)
            qty_str = f"{int(qty_num)}支"
        items.append({
            "key": f"inv_{inv.id}_{i}",
            "品名": inv.product_name or "",
            "规格型号": spec,
            "材质": inv.material or "",
            "数量": qty_str,
            "数量_数值": qty_num,
            "单价": unit_price,
            "备注": (inv.remark or "").strip(),
        })
    return {"items": items}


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
