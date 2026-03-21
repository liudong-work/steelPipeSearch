"""报价单解析：图片/手写/文档 → 结构化询价项 → 查价"""
import base64
import json
import re
from pathlib import Path
from typing import Any

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from config import settings
from tools.price_query import price_query_first

EXTRACT_ITEMS_PROMPT = """你是一个钢管询价单解析助手。用户会提供一段文字或一张图片（可能是手写、文档、列表），请**仅根据实际看到的内容**识别出所有钢管询价项，不要编造。

每条询价项请提取为结构化字段：
- 品名：无缝钢管、焊管、镀锌管、方管、合金管、不锈钢管 等
- 外径：数字 mm（108、219、DN200 可转为 219）
- 壁厚：数字 mm（4.5、6、8）
- 材质：20#、Q235B、Q345B、304 等
- 数量：数字+单位（如 10吨、100支）
- 备注：其他说明

**重要**：只输出你在内容中真实看到的询价项。若没有看到任何钢管规格/数量信息，必须只输出 []。
输出格式：仅一个 JSON 数组，不要 markdown 代码块、不要其它文字。例如：
[{"品名":"...","外径":0,"壁厚":0,"材质":"...","数量":"...","备注":"..."}]
"""


def _build_llm(use_vision: bool = False):
    """use_vision=True 时使用 LLM_VISION_MODEL（支持识图），未配置则用 LLM_MODEL"""
    model = settings.LLM_MODEL
    if use_vision and getattr(settings, "LLM_VISION_MODEL", None) and str(settings.LLM_VISION_MODEL).strip():
        model = str(settings.LLM_VISION_MODEL).strip()
    return ChatOpenAI(
        model=model,
        openai_api_key=settings.LLM_API_KEY,
        openai_api_base=settings.LLM_BASE_URL,
        temperature=0.1,
    )


def _image_to_content(image_base64: str, mime: str = "image/jpeg") -> dict:
    return {
        "type": "image_url",
        "image_url": {"url": f"data:{mime};base64,{image_base64}"},
    }


def _parse_items_from_llm_response(text: str) -> list[dict]:
    """从 LLM 返回中解析 JSON 数组"""
    text = text.strip()
    # 去掉 markdown 代码块
    if "```" in text:
        m = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
        if m:
            text = m.group(1).strip()
    try:
        arr = json.loads(text)
        if isinstance(arr, list):
            return arr
    except json.JSONDecodeError:
        pass
    return []


async def image_to_text(image_bytes: bytes, mime: str = "image/jpeg") -> str:
    """用视觉模型把图片转成文字描述（用于手写/文档图片）"""
    b64 = base64.b64encode(image_bytes).decode("ascii")
    llm = _build_llm(use_vision=True)
    content = [
        {"type": "text", "text": "请识别图片中的全部文字内容（手写、打印均可），按原文顺序逐行输出，不要遗漏。若为表格或列表，保持行列结构。"},
        _image_to_content(b64, mime),
    ]
    msg = HumanMessage(content=content)
    resp = await llm.ainvoke([msg])
    return (resp.content or "").strip()


async def text_to_items(text: str) -> list[dict]:
    """从一段文字中提取询价项（手写识别结果或文档片段）"""
    if not text.strip():
        return []
    llm = _build_llm()
    msg = HumanMessage(content=text)
    resp = await llm.ainvoke([SystemMessage(content=EXTRACT_ITEMS_PROMPT), msg])
    return _parse_items_from_llm_response(resp.content or "[]")


async def image_to_items(image_bytes: bytes, mime: str = "image/jpeg") -> list[dict]:
    """从图片中直接提取询价项（需使用支持视觉的模型）"""
    b64 = base64.b64encode(image_bytes).decode("ascii")
    llm = _build_llm(use_vision=True)
    content = [
        {"type": "text", "text": EXTRACT_ITEMS_PROMPT},
        _image_to_content(b64, mime),
    ]
    msg = HumanMessage(content=content)
    resp = await llm.ainvoke([msg])
    return _parse_items_from_llm_response(resp.content or "[]")


def _norm_num(v: Any) -> float:
    if v is None:
        return 0
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace(" ", "")
    try:
        return float(re.sub(r"[^\d.]", "", s) or 0)
    except Exception:
        return 0


def search_price_for_item(item: dict) -> dict | None:
    """根据一条询价项查报价，返回第一条匹配记录的 dict 或 None"""
    product_name = (item.get("品名") or "").strip() or "无缝钢管"
    outer_diameter = _norm_num(item.get("外径"))
    wall_thickness = _norm_num(item.get("壁厚"))
    material = (item.get("材质") or "").strip()
    manufacturer = (item.get("钢厂") or item.get("钢厂/品牌") or "").strip()
    return price_query_first(
        product_name=product_name,
        outer_diameter=outer_diameter,
        wall_thickness=wall_thickness,
        material=material,
        manufacturer=manufacturer or None,
    )


def build_quotation_rows(items: list[dict]) -> list[dict]:
    """为每条询价项查价，生成可编辑的报价单行（前端用）"""
    rows = []
    for i, item in enumerate(items):
        price_row = search_price_for_item(item)
        quantity_str = (item.get("数量") or "").strip() or "1"
        quantity_num = _norm_num(quantity_str)
        if quantity_num <= 0:
            quantity_num = 1
        unit_price = None
        spec = ""
        if price_row:
            unit_price = price_row.get("单价(元)")
            spec = (price_row.get("规格型号") or "").strip()
        rows.append({
            "key": f"row_{i}",
            "品名": (item.get("品名") or "").strip() or "无缝钢管",
            "规格型号": spec or (item.get("规格") or f"{item.get('外径')}*{item.get('壁厚')}" or "").strip(),
            "材质": (item.get("材质") or "").strip(),
            "数量": quantity_str,
            "数量_数值": quantity_num,
            "单价": unit_price,
            "备注": (item.get("备注") or "").strip(),
        })
    return rows


async def parse_and_search(
    image_bytes: bytes | None = None,
    text: str | None = None,
    mime: str = "image/jpeg",
) -> dict:
    """
    统一入口：图片或文本 → 解析询价项 → 查价。
    返回 {"items": [...], "source": "image"|"text", "message": "可选提示"}
    """
    items = []
    source = "text"
    message = ""

    if image_bytes:
        source = "image"
        items = await image_to_items(image_bytes, mime)
        if not items:
            # 视觉模型可能只返回描述文字，先图转文再解析
            desc = await image_to_text(image_bytes, mime)
            if desc:
                items = await text_to_items(desc)
        if not items:
            message = "未能从图片中识别出询价项。请确认图片清晰且包含钢管规格/数量；若当前模型不支持识图，请在 .env 中配置 LLM_VISION_MODEL 为支持视觉的模型（如 qwen-vl-max）。"

    if not items and text:
        source = "text"
        items = await text_to_items(text)

    if not items and image_bytes and text:
        items = await text_to_items(text)
        source = "text"

    return {
        "items": build_quotation_rows(items),
        "source": source,
        "message": message.strip() or None,
    }
