"""初始化示例数据：报价和库存"""
from datetime import date, timedelta
from database.connection import engine, SessionLocal, init_db
from database.models import PriceQuote, Inventory

SAMPLE_PRICES = [
    # 无缝钢管
    {"product_name": "无缝钢管", "specification": "Φ108×4.5", "outer_diameter": 108, "wall_thickness": 4.5,
     "material": "20#", "manufacturer": "宝钢", "unit": "吨", "price": 5200, "quote_date": date.today(), "remark": "国标GB/T8163"},
    {"product_name": "无缝钢管", "specification": "Φ108×6", "outer_diameter": 108, "wall_thickness": 6,
     "material": "20#", "manufacturer": "天钢", "unit": "吨", "price": 5100, "quote_date": date.today(), "remark": "国标GB/T8163"},
    {"product_name": "无缝钢管", "specification": "Φ159×6", "outer_diameter": 159, "wall_thickness": 6,
     "material": "20#", "manufacturer": "宝钢", "unit": "吨", "price": 5350, "quote_date": date.today(), "remark": "国标GB/T8163"},
    {"product_name": "无缝钢管", "specification": "Φ219×8", "outer_diameter": 219, "wall_thickness": 8,
     "material": "20#", "manufacturer": "包钢", "unit": "吨", "price": 5000, "quote_date": date.today(), "remark": "国标GB/T8162"},
    {"product_name": "无缝钢管", "specification": "Φ273×10", "outer_diameter": 273, "wall_thickness": 10,
     "material": "20#", "manufacturer": "成都钢铁", "unit": "吨", "price": 5150, "quote_date": date.today(), "remark": ""},
    {"product_name": "无缝钢管", "specification": "Φ325×12", "outer_diameter": 325, "wall_thickness": 12,
     "material": "20#", "manufacturer": "宝钢", "unit": "吨", "price": 5400, "quote_date": date.today(), "remark": ""},
    {"product_name": "无缝钢管", "specification": "Φ108×4.5", "outer_diameter": 108, "wall_thickness": 4.5,
     "material": "Q345B", "manufacturer": "天钢", "unit": "吨", "price": 5500, "quote_date": date.today(), "remark": "低合金"},
    {"product_name": "无缝钢管", "specification": "Φ159×8", "outer_diameter": 159, "wall_thickness": 8,
     "material": "Q345B", "manufacturer": "包钢", "unit": "吨", "price": 5450, "quote_date": date.today(), "remark": "低合金"},
    {"product_name": "无缝钢管", "specification": "Φ219×10", "outer_diameter": 219, "wall_thickness": 10,
     "material": "45#", "manufacturer": "宝钢", "unit": "吨", "price": 5800, "quote_date": date.today(), "remark": "机械用管"},
    # 焊管
    {"product_name": "焊管", "specification": "Φ48×3.5", "outer_diameter": 48, "wall_thickness": 3.5,
     "material": "Q235B", "manufacturer": "友发", "unit": "吨", "price": 4200, "quote_date": date.today(), "remark": "架子管"},
    {"product_name": "焊管", "specification": "Φ89×4", "outer_diameter": 89, "wall_thickness": 4,
     "material": "Q235B", "manufacturer": "利达", "unit": "吨", "price": 4300, "quote_date": date.today(), "remark": ""},
    {"product_name": "焊管", "specification": "Φ114×4", "outer_diameter": 114, "wall_thickness": 4,
     "material": "Q235B", "manufacturer": "友发", "unit": "吨", "price": 4250, "quote_date": date.today(), "remark": ""},
    # 镀锌管
    {"product_name": "镀锌管", "specification": "DN50", "outer_diameter": 60, "wall_thickness": 3.5,
     "material": "Q235B", "manufacturer": "利达", "unit": "吨", "price": 5000, "quote_date": date.today(), "remark": "热镀锌"},
    {"product_name": "镀锌管", "specification": "DN100", "outer_diameter": 114, "wall_thickness": 4,
     "material": "Q235B", "manufacturer": "友发", "unit": "吨", "price": 4950, "quote_date": date.today(), "remark": "热镀锌"},
    {"product_name": "镀锌管", "specification": "DN150", "outer_diameter": 165, "wall_thickness": 4.5,
     "material": "Q235B", "manufacturer": "利达", "unit": "吨", "price": 5100, "quote_date": date.today(), "remark": "热镀锌"},
    # 方矩管
    {"product_name": "方管", "specification": "50×50×3", "outer_diameter": 50, "wall_thickness": 3,
     "material": "Q235B", "manufacturer": "天津方管厂", "unit": "吨", "price": 4500, "quote_date": date.today(), "remark": ""},
    {"product_name": "矩形管", "specification": "100×50×4", "outer_diameter": 100, "wall_thickness": 4,
     "material": "Q235B", "manufacturer": "天津方管厂", "unit": "吨", "price": 4550, "quote_date": date.today(), "remark": ""},
    # 合金管
    {"product_name": "合金管", "specification": "Φ159×10", "outer_diameter": 159, "wall_thickness": 10,
     "material": "15CrMo", "manufacturer": "宝钢", "unit": "吨", "price": 7500, "quote_date": date.today(), "remark": "耐高温"},
    {"product_name": "合金管", "specification": "Φ219×12", "outer_diameter": 219, "wall_thickness": 12,
     "material": "12Cr1MoV", "manufacturer": "天钢", "unit": "吨", "price": 8200, "quote_date": date.today(), "remark": "电力用管"},
    # 不锈钢管
    {"product_name": "不锈钢管", "specification": "Φ57×3.5", "outer_diameter": 57, "wall_thickness": 3.5,
     "material": "304", "manufacturer": "太钢", "unit": "吨", "price": 16000, "quote_date": date.today(), "remark": ""},
    {"product_name": "不锈钢管", "specification": "Φ108×4", "outer_diameter": 108, "wall_thickness": 4,
     "material": "304", "manufacturer": "太钢", "unit": "吨", "price": 15800, "quote_date": date.today(), "remark": ""},
    {"product_name": "不锈钢管", "specification": "Φ159×6", "outer_diameter": 159, "wall_thickness": 6,
     "material": "316L", "manufacturer": "太钢", "unit": "吨", "price": 22000, "quote_date": date.today(), "remark": "耐腐蚀"},
]

SAMPLE_INVENTORY = [
    {"product_name": "无缝钢管", "specification": "Φ108×4.5", "outer_diameter": 108, "wall_thickness": 4.5,
     "material": "20#", "length": 6.0, "manufacturer": "宝钢", "quantity": 200, "weight": 28.5,
     "warehouse": "一号库", "stock_in_date": date.today() - timedelta(days=5), "remark": ""},
    {"product_name": "无缝钢管", "specification": "Φ108×6", "outer_diameter": 108, "wall_thickness": 6,
     "material": "20#", "length": 6.0, "manufacturer": "天钢", "quantity": 150, "weight": 23.2,
     "warehouse": "一号库", "stock_in_date": date.today() - timedelta(days=3), "remark": ""},
    {"product_name": "无缝钢管", "specification": "Φ159×6", "outer_diameter": 159, "wall_thickness": 6,
     "material": "20#", "length": 12.0, "manufacturer": "宝钢", "quantity": 80, "weight": 21.8,
     "warehouse": "二号库", "stock_in_date": date.today() - timedelta(days=7), "remark": ""},
    {"product_name": "无缝钢管", "specification": "Φ219×8", "outer_diameter": 219, "wall_thickness": 8,
     "material": "20#", "length": 12.0, "manufacturer": "包钢", "quantity": 60, "weight": 25.3,
     "warehouse": "二号库", "stock_in_date": date.today() - timedelta(days=2), "remark": ""},
    {"product_name": "无缝钢管", "specification": "Φ273×10", "outer_diameter": 273, "wall_thickness": 10,
     "material": "20#", "length": 12.0, "manufacturer": "成都钢铁", "quantity": 40, "weight": 23.6,
     "warehouse": "三号库", "stock_in_date": date.today() - timedelta(days=10), "remark": ""},
    {"product_name": "无缝钢管", "specification": "Φ108×4.5", "outer_diameter": 108, "wall_thickness": 4.5,
     "material": "Q345B", "length": 6.0, "manufacturer": "天钢", "quantity": 100, "weight": 14.3,
     "warehouse": "一号库", "stock_in_date": date.today() - timedelta(days=1), "remark": "低合金"},
    {"product_name": "焊管", "specification": "Φ48×3.5", "outer_diameter": 48, "wall_thickness": 3.5,
     "material": "Q235B", "length": 6.0, "manufacturer": "友发", "quantity": 500, "weight": 18.9,
     "warehouse": "四号库", "stock_in_date": date.today() - timedelta(days=4), "remark": "架子管"},
    {"product_name": "焊管", "specification": "Φ114×4", "outer_diameter": 114, "wall_thickness": 4,
     "material": "Q235B", "length": 6.0, "manufacturer": "友发", "quantity": 120, "weight": 9.5,
     "warehouse": "四号库", "stock_in_date": date.today() - timedelta(days=6), "remark": ""},
    {"product_name": "镀锌管", "specification": "DN100", "outer_diameter": 114, "wall_thickness": 4,
     "material": "Q235B", "length": 6.0, "manufacturer": "友发", "quantity": 300, "weight": 23.7,
     "warehouse": "五号库", "stock_in_date": date.today() - timedelta(days=8), "remark": "热镀锌"},
    {"product_name": "镀锌管", "specification": "DN150", "outer_diameter": 165, "wall_thickness": 4.5,
     "material": "Q235B", "length": 6.0, "manufacturer": "利达", "quantity": 180, "weight": 18.2,
     "warehouse": "五号库", "stock_in_date": date.today() - timedelta(days=3), "remark": "热镀锌"},
    {"product_name": "方管", "specification": "50×50×3", "outer_diameter": 50, "wall_thickness": 3,
     "material": "Q235B", "length": 6.0, "manufacturer": "天津方管厂", "quantity": 400, "weight": 13.8,
     "warehouse": "四号库", "stock_in_date": date.today() - timedelta(days=5), "remark": ""},
    {"product_name": "合金管", "specification": "Φ159×10", "outer_diameter": 159, "wall_thickness": 10,
     "material": "15CrMo", "length": 12.0, "manufacturer": "宝钢", "quantity": 30, "weight": 8.5,
     "warehouse": "三号库", "stock_in_date": date.today() - timedelta(days=15), "remark": "耐高温"},
    {"product_name": "不锈钢管", "specification": "Φ108×4", "outer_diameter": 108, "wall_thickness": 4,
     "material": "304", "length": 6.0, "manufacturer": "太钢", "quantity": 50, "weight": 4.8,
     "warehouse": "六号库", "stock_in_date": date.today() - timedelta(days=12), "remark": ""},
    {"product_name": "不锈钢管", "specification": "Φ159×6", "outer_diameter": 159, "wall_thickness": 6,
     "material": "316L", "length": 6.0, "manufacturer": "太钢", "quantity": 25, "weight": 3.5,
     "warehouse": "六号库", "stock_in_date": date.today() - timedelta(days=9), "remark": "耐腐蚀"},
]


def seed_data():
    """填充示例数据"""
    init_db()
    db = SessionLocal()
    try:
        if db.query(PriceQuote).count() > 0:
            print("数据库已有数据，跳过初始化。")
            return

        for item in SAMPLE_PRICES:
            db.add(PriceQuote(**item))
        for item in SAMPLE_INVENTORY:
            db.add(Inventory(**item))
        db.commit()
        print(f"已初始化 {len(SAMPLE_PRICES)} 条报价数据, {len(SAMPLE_INVENTORY)} 条库存数据。")
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
