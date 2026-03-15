from sqlalchemy import Column, Integer, String, Float, Date
from database.connection import Base


class PriceQuote(Base):
    """报价表"""
    __tablename__ = "price_quotes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_name = Column(String(100), nullable=False, comment="品名")
    specification = Column(String(100), comment="规格型号")
    outer_diameter = Column(Float, comment="外径(mm)")
    wall_thickness = Column(Float, comment="壁厚(mm)")
    material = Column(String(50), comment="材质")
    manufacturer = Column(String(100), comment="钢厂/品牌")
    unit = Column(String(20), default="吨", comment="计量单位")
    price = Column(Float, comment="单价(元)")
    quote_date = Column(Date, comment="报价日期")
    remark = Column(String(200), comment="备注")

    def to_dict(self):
        return {
            "id": self.id,
            "品名": self.product_name,
            "规格型号": self.specification,
            "外径(mm)": self.outer_diameter,
            "壁厚(mm)": self.wall_thickness,
            "材质": self.material,
            "钢厂/品牌": self.manufacturer,
            "计量单位": self.unit,
            "单价(元)": self.price,
            "报价日期": str(self.quote_date) if self.quote_date else None,
            "备注": self.remark,
        }


class Inventory(Base):
    """库存表"""
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_name = Column(String(100), nullable=False, comment="品名")
    specification = Column(String(100), comment="规格型号")
    outer_diameter = Column(Float, comment="外径(mm)")
    wall_thickness = Column(Float, comment="壁厚(mm)")
    material = Column(String(50), comment="材质")
    length = Column(Float, comment="长度(m)")
    manufacturer = Column(String(100), comment="钢厂/品牌")
    quantity = Column(Integer, comment="数量(支)")
    weight = Column(Float, comment="重量(吨)")
    warehouse = Column(String(100), comment="仓库")
    stock_in_date = Column(Date, comment="入库日期")
    remark = Column(String(200), comment="备注")

    def to_dict(self):
        return {
            "id": self.id,
            "品名": self.product_name,
            "规格型号": self.specification,
            "外径(mm)": self.outer_diameter,
            "壁厚(mm)": self.wall_thickness,
            "材质": self.material,
            "长度(m)": self.length,
            "钢厂/品牌": self.manufacturer,
            "数量(支)": self.quantity,
            "重量(吨)": self.weight,
            "仓库": self.warehouse,
            "入库日期": str(self.stock_in_date) if self.stock_in_date else None,
            "备注": self.remark,
        }
