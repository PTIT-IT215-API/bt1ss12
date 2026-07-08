from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
Base = declarative_base()

class ProductModel(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)

# Optional: Uncomment to create tables if they don't exist (run once)
# Base.metadata.create_all(bind=engine)

class ProductUpdate(BaseModel):
    name: str
    price: float

app = FastAPI()

# 5.1. Tạo hàm Dependency để quản lý Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.put("/products/{product_id}")
# 5.2. Sửa API cập nhật sản phẩm
def update_product(product_id: int, product_update: ProductUpdate, db: Session = Depends(get_db)):
    product = db.query(ProductModel).filter(
        ProductModel.id == product_id
    ).first()

    if product is None:
        # Nếu sản phẩm không tồn tại, hệ thống trả về lỗi 404 Not Found.
        raise HTTPException(status_code=404, detail="Product not found")

    # Cập nhật name và price
    product.name = product_update.name
    product.price = product_update.price

    # Gọi db.commit() để lưu dữ liệu
    db.commit()
    # Gọi db.refresh(product) để lấy dữ liệu mới nhất (bao gồm cả các trường không được update trực tiếp nếu có trigger hoặc giá trị mặc định được set bởi DB)
    db.refresh(product)

    # Trả về thông tin sản phẩm sau khi cập nhật.
    return {
        "message": "Product updated successfully",
        "data": {
            "id": product.id,
            "name": product.name,
            "price": product.price
        }
    }