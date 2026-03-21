"""报价查询工具"""
import json
from langchain_core.tools import tool
from sqlalchemy import or_

from database.connection import SessionLocal
from database.models import PriceQuote


@tool
def price_query(
    product_name: str = "",
    outer_diameter: float = 0,
    wall_thickness: float = 0,
    material: str = "",
    manufacturer: str = "",
) -> str:
    """查询钢管报价/价格信息。
    参数说明:
    - product_name: 品名，如"无缝钢管"、"焊管"、"镀锌管"、"方管"、"合金管"、"不锈钢管"等
    - outer_diameter: 外径(mm)，如 108、159、219 等数字
    - wall_thickness: 壁厚(mm)，如 4.5、6、8 等数字
    - material: 材质，如"20#"、"Q345B"、"Q235B"、"304"、"316L"、"15CrMo"等
    - manufacturer: 钢厂/品牌，如"宝钢"、"天钢"、"友发"等
    所有参数均可选，至少提供一项作为查询条件。"""
    db = SessionLocal()
    try:
        q = db.query(PriceQuote)

        if product_name:
            q = q.filter(PriceQuote.product_name.contains(product_name))
        if outer_diameter > 0:
            q = q.filter(PriceQuote.outer_diameter == outer_diameter)
        if wall_thickness > 0:
            q = q.filter(PriceQuote.wall_thickness == wall_thickness)
        if material:
            q = q.filter(PriceQuote.material.contains(material))
        if manufacturer:
            q = q.filter(PriceQuote.manufacturer.contains(manufacturer))

        results = q.order_by(PriceQuote.quote_date.desc()).limit(20).all()

        if not results:
            return "未查到匹配的报价记录。请尝试放宽查询条件。"

        rows = [r.to_dict() for r in results]
        table = f"共查到 {len(rows)} 条报价记录：\n\n"
        table += "| 品名 | 规格型号 | 材质 | 钢厂/品牌 | 单价(元/吨) | 报价日期 | 备注 |\n"
        table += "|------|----------|------|-----------|-------------|----------|------|\n"
        for r in rows:
            table += (
                f"| {r['品名']} | {r['规格型号']} | {r['材质']} | {r['钢厂/品牌']} "
                f"| {r['单价(元)']} | {r['报价日期']} | {r['备注'] or ''} |\n"
            )
        return table
    finally:
        db.close()


def price_query_first(
    product_name: str = "",
    outer_diameter: float = 0,
    wall_thickness: float = 0,
    material: str = "",
    manufacturer: str = "",
) -> dict | None:
    """查询一条最匹配的报价记录，供报价单解析使用。返回 dict 或 None。"""
    db = SessionLocal()
    try:
        q = db.query(PriceQuote)
        if product_name:
            q = q.filter(PriceQuote.product_name.contains(product_name))
        if outer_diameter > 0:
            q = q.filter(PriceQuote.outer_diameter == outer_diameter)
        if wall_thickness > 0:
            q = q.filter(PriceQuote.wall_thickness == wall_thickness)
        if material:
            q = q.filter(PriceQuote.material.contains(material))
        if manufacturer:
            q = q.filter(PriceQuote.manufacturer.contains(manufacturer))
        row = q.order_by(PriceQuote.quote_date.desc()).first()
        return row.to_dict() if row else None
    finally:
        db.close()
