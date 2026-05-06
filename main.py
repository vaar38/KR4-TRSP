from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from db import engine, Base, SessionLocal
from models import Product
from schemas import ProductCreate, ProductResponse, User, ErrorResponse
from exceptions import CustomExceptionA, CustomExceptionB, ResourceNotFoundError
from routers import users

app = FastAPI(title="KR4 API", version="1.0.0")

# Подключение роутеров
app.include_router(users.router)


# Создание таблиц при запуске
@app.on_event("startup")
def init_db():
    Base.metadata.create_all(bind=engine)


# Обработчики исключений
@app.exception_handler(CustomExceptionA)
async def custom_exception_a_handler(request: Request, exc: CustomExceptionA):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            error_type="CustomExceptionA",
            message=exc.detail,
            details="Please check your request parameters"
        ).dict()
    )


@app.exception_handler(CustomExceptionB)
async def custom_exception_b_handler(request: Request, exc: CustomExceptionB):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            error_type="CustomExceptionB",
            message=exc.detail,
            details="The requested resource does not exist"
        ).dict()
    )


@app.exception_handler(ResourceNotFoundError)
async def resource_not_found_handler(request: Request, exc: ResourceNotFoundError):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            error_type="ResourceNotFound",
            message=exc.detail,
            details="Please verify the resource ID"
        ).dict()
    )


# Эндпоинты для продуктов
@app.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate):
    db = SessionLocal()
    try:
        if product.price < 0:
            raise CustomExceptionA(detail="Price cannot be negative")

        if product.title.lower() == "invalid":
            raise CustomExceptionB(detail="Invalid product title")

        db_product = Product(
            title=product.title,
            price=product.price,
            count=product.count,
            description=None
        )
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        return db_product
    finally:
        db.close()


@app.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int):
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise ResourceNotFoundError(product_id)
        return product
    finally:
        db.close()


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int):
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise ResourceNotFoundError(product_id)
        db.delete(product)
        db.commit()
    finally:
        db.close()


# Эндпоинт для валидации
@app.post("/users/validate", status_code=status.HTTP_201_CREATED)
async def validate_user(user: User):
    return {
        "message": "User data is valid",
        "username": user.username,
        "email": user.email,
        "age": user.age
    }


# Эндпоинт для демонстрации исключений
@app.get("/exceptions/{exception_type}")
def trigger_exception(exception_type: str):
    if exception_type == "A":
        raise CustomExceptionA("This is a custom exception A")
    elif exception_type == "B":
        raise CustomExceptionB("This is a custom exception B")
    else:
        return {"message": "No exception triggered"}