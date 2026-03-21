"""库存查询工具"""
from langchain_core.tools import tool

from database.connection import SessionLocal
from database.models import Inventory


@tool
def stock_query(
    product_name: str = "",
    outer_diameter: float = 0,
    wall_thickness: float = 0,
    material: str = "",
    manufacturer: str = "",
    warehouse: str = "",
) -> str:
    """查询钢管库存信息，包括库存数量、重量、仓库位置等。
    参数说明:
    - product_name: 品名，如"无缝钢管"、"焊管"、"镀锌管"、"方管"、"合金管"、"不锈钢管"等
    - outer_diameter: 外径(mm)，如 108、159、219 等数字
    - wall_thickness: 壁厚(mm)，如 4.5、6、8 等数字
    - material: 材质，如"20#"、"Q345B"、"Q235B"、"304"、"316L"等
    - manufacturer: 钢厂/品牌
    - warehouse: 仓库名称
    所有参数均可选，至少提供一项作为查询条件。"""
    db = SessionLocal()
    try:
        q = db.query(Inventory)

        if product_name:
            q = q.filter(Inventory.product_name.contains(product_name))
        if outer_diameter > 0:
            q = q.filter(Inventory.outer_diameter == outer_diameter)
        if wall_thickness > 0:
            q = q.filter(Inventory.wall_thickness == wall_thickness)
        if material:
            q = q.filter(Inventory.material.contains(material))
        if manufacturer:
            q = q.filter(Inventory.manufacturer.contains(manufacturer))
        if warehouse:
            q = q.filter(Inventory.warehouse.contains(warehouse))

        results = q.order_by(Inventory.stock_in_date.desc()).limit(20).all()

        if not results:
            return "未查到匹配的库存记录。请尝试放宽查询条件。"

        rows = [r.to_dict() for r in results]
        table = f"共查到 {len(rows)} 条库存记录：\n\n"
        table += "| 品名 | 规格型号 | 材质 | 钢厂/品牌 | 数量(支) | 重量(吨) | 长度(m) | 仓库 | 入库日期 | 备注 |\n"
        table += "|------|----------|------|-----------|----------|----------|---------|------|----------|------|\n"
        for r in rows:
            table += (
                f"| {r['品名']} | {r['规格型号']} | {r['材质']} | {r['钢厂/品牌']} "
                f"| {r['数量(支)']} | {r['重量(吨)']} | {r['长度(m)']} "
                f"| {r['仓库']} | {r['入库日期']} | {r['备注'] or ''} |\n"
            )
        return table
    finally:
        db.close()


def inventory_search(
    product_name: str = "",
    outer_diameter: float = 0,
    wall_thickness: float = 0,
    material: str = "",
    manufacturer: str = "",
    warehouse: str = "",
    limit: int = 50,
) -> list:
    """查询库存并返回结构化列表，供前端勾选后生成报价单。"""
    db = SessionLocal()
    try:
        q = db.query(Inventory)
        if product_name:
            q = q.filter(Inventory.product_name.contains(product_name))
        if outer_diameter > 0:
            q = q.filter(Inventory.outer_diameter == outer_diameter)
        if wall_thickness > 0:
            q = q.filter(Inventory.wall_thickness == wall_thickness)
        if material:
            q = q.filter(Inventory.material.contains(material))
        if manufacturer:
            q = q.filter(Inventory.manufacturer.contains(manufacturer))
        if warehouse:
            q = q.filter(Inventory.warehouse.contains(warehouse))
        results = q.order_by(Inventory.stock_in_date.desc()).limit(limit).all()
        out = []
        for r in results:
            d = r.to_dict()
            d["id"] = r.id
            out.append(d)
        return out
    finally:
        db.close()
