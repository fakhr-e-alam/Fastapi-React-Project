from fastapi import FastAPI, HTTPException
from schemas import productSchema
from database import session, engine
import database_models
from sqlalchemy.orm import Session
from fastapi import Depends
from fastapi.middleware.cors import CORSMiddleware

def get_db():
    db=session()
    try:
        yield db
    finally:
        db.close()


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
database_models.Base.metadata.create_all(bind=engine)

products_list = [
    productSchema(id=1, name="Laptop", description="A high-performance laptop", price=999.99, quantity=10),
    productSchema(id=2, name="Smartphone", description="A latest model smartphone", price=499.99, quantity=20),
    productSchema(id=3, name="Tablet", description="A portable tablet device", price=299.99, quantity=15),
    productSchema(id=4, name="Headphones", description="Wireless headphones with noise cancellation", price=79.99, quantity=25),
    productSchema(id=6, name="Smartwatch", description="A smartwatch with various features", price=199.99, quantity=30),
]
#addning products in the database

def init_db():
    db = session()
    try:
        count = db.query(database_models.Product).count()
        if count == 0:
            for product in products_list:
                db.add(database_models.Product(**product.model_dump()))
            db.commit()
    finally:
        db.close()


@app.on_event("startup")
def startup_event():
    init_db()

@app.get("/")
def root():
    return {"message": "FastAPI is running and calmily"}

#injecting dependency
@app.get("/products")
def get_all_products(db:Session= Depends(get_db)):

    db_products=db.query(database_models.Product).all()
    return db_products
#getting thruoghdata base 
@app.get("/product/{product_id}")
def get_product_by_id(product_id: int, db:Session= Depends(get_db)):
    db_product=db.query(database_models.Product).filter(database_models.Product.id==product_id).first()
    if db_product:
        return db_product
    raise HTTPException(status_code=404, detail="Product not found")


@app.post("/products")
def add_product(product: productSchema, db: Session = Depends(get_db)):
    db_product = database_models.Product(**product.model_dump())
    
    db.add(db_product)
    db.commit()
    db.refresh(db_product)

    return db_product

@app.put("/products/{id}")
def update_product(id: int, product: productSchema, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Update fields dynamically
    for key, value in product.model_dump().items():
        setattr(db_product, key, value)
    
    db.commit()
    db.refresh(db_product)
    
    return db_product 

@app.delete("/products/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(db_product)
    db.commit()
    
    return {"message": f"Product with id {id} deleted successfully"}
