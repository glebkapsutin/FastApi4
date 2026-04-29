from itertools import count
from threading import Lock

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.exceptions import AppBaseException, CustomExceptionA, CustomExceptionB

app = FastAPI(title='KR4 FastAPI App')

memory_db: dict[int, dict] = {}
_id_seq = count(start=1)
_id_lock = Lock()


@app.exception_handler(AppBaseException)
async def app_base_exception_handler(_request, exc: AppBaseException):
    payload = schemas.ErrorResponse(error_code=exc.error_code, message=exc.message)
    return JSONResponse(status_code=exc.status_code, content=payload.model_dump())


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request, exc: RequestValidationError):
    payload = schemas.ValidationErrorResponse(
        error_code='VALIDATION_ERROR',
        message='Validation failed for request payload',
        details=exc.errors(),
    )
    return JSONResponse(status_code=422, content=payload.model_dump())


def next_user_id() -> int:
    with _id_lock:
        return next(_id_seq)


def reset_user_store() -> None:
    global _id_seq
    with _id_lock:
        memory_db.clear()
        _id_seq = count(start=1)


@app.get('/')
def root() -> dict:
    return {'message': 'KR4 project is running'}


@app.post('/validate-user', response_model=schemas.ValidationUserPayload)
def validate_user(payload: schemas.ValidationUserPayload) -> schemas.ValidationUserPayload:
    return payload


@app.get('/demo/custom-a')
def demo_custom_a() -> None:
    raise CustomExceptionA('Business rule A failed')


@app.get('/demo/custom-b/{resource_id}')
def demo_custom_b(resource_id: int) -> dict:
    if resource_id != 1:
        raise CustomExceptionB(f'Resource with id={resource_id} not found')
    return {'id': resource_id, 'status': 'ok'}


@app.post('/products', response_model=schemas.ProductRead, status_code=201)
def create_product(payload: schemas.ProductCreate, db: Session = Depends(get_db)) -> models.Product:
    product = models.Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@app.get('/products', response_model=list[schemas.ProductRead])
def list_products(db: Session = Depends(get_db)) -> list[models.Product]:
    return db.query(models.Product).order_by(models.Product.id.asc()).all()


@app.get('/products/{product_id}', response_model=schemas.ProductRead)
def get_product(product_id: int, db: Session = Depends(get_db)) -> models.Product:
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise CustomExceptionB(f'Product with id={product_id} not found')
    return product


@app.post('/users', response_model=schemas.MemoryUserOut, status_code=201)
def create_user(user: schemas.MemoryUserIn) -> dict:
    user_id = next_user_id()
    memory_db[user_id] = user.model_dump()
    return {'id': user_id, **memory_db[user_id]}


@app.get('/users/{user_id}', response_model=schemas.MemoryUserOut)
def get_user(user_id: int) -> dict:
    if user_id not in memory_db:
        raise HTTPException(status_code=404, detail='User not found')
    return {'id': user_id, **memory_db[user_id]}


@app.delete('/users/{user_id}', status_code=204)
def delete_user(user_id: int) -> Response:
    if memory_db.pop(user_id, None) is None:
        raise HTTPException(status_code=404, detail='User not found')
    return Response(status_code=204)
