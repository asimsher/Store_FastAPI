from fastapi import Depends, HTTPException, APIRouter, Query
from store_app.db.models import Product
from store_app.db.schema import ProductGetSchema, ProductCreateSchema
from store_app.db.database import SessionLocal
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from fastapi_pagination import Page, paginate
async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


product_router = APIRouter( prefix='/product', tags=['Product'] )


@product_router.get( '/', response_model=Page[ProductGetSchema] )
async def list_product(min_price: Optional[float] = Query(None, alias='price[from]'),
                       max_price: Optional[float] = Query(None, alias='price[to]'),
                       order_by: Optional[str] = Query(None, regex='^(asc|desc)$'),
                       db: Session = Depends( get_db )):
    query = db.query( Product )

    if min_price is not None:
        query = query.filter(Product.price >= min_price )

    if max_price is not None:
        query = query.filter(Product.price <= max_price )
    products = query.all()

    if order_by == 'asc':
        query = query.order_by(asc(Product.price))
    elif order_by == 'desc':
        query = query.order_by(desc(Product.price))


    if not products:
        raise HTTPException( status_code=404, detail='Product not found' )

    return paginate(products)


@product_router.get( '/search/', response_model=List[ProductGetSchema] )
async def search_product(product_name: str, db: Session = Depends( get_db )):
    product_db = db.query( Product ).filter( Product.product_name.ilike( f'%{product_name}%' ) ).all()
    if not product_db:
        raise HTTPException( status_code=404, detail='Product Not Found' )
    return product_db


@product_router.post( '/', response_model=ProductGetSchema )
async def product_create(product: ProductCreateSchema, db: Session = Depends( get_db )):
    product_db = Product( **product.dict() )
    db.add( product_db )
    db.commit()
    db.refresh( product_db )
    return product_db


# @product_router.get( '/', response_model=List[ProductGetSchema] )
# async def product_list(db: Session = Depends( get_db )):
#     return db.query( Product ).all()


@product_router.get( '/{product_id}', response_model=ProductGetSchema )
async def product_detail(product_id: int, db: Session = Depends( get_db )):
    product_db = db.query( Product ).filter( Product.id == product_id ).first()
    if not product_db:
        raise HTTPException( status_code=404, detail='Product Not Found' )
    return product_db


@product_router.put( '/{product_id}', response_model=dict )
async def product_update(product: ProductCreateSchema, product_id: int,
                         db: Session = Depends( get_db )):
    product_db = db.query( Product ).filter( Product.id == product_id ).first()
    if not product_db:
        raise HTTPException( status_code=404, detail='Product Not Found' )
    for product_key, product_value in product.dict().items():
        setattr( product_db, product_key, product_value )

    db.commit()
    db.refresh( product_db )
    return {'message': 'Updated'}


@product_router.delete( '/{product_id}', response_model=dict )
async def product_delete(product_id: int,
                         db: Session = Depends( get_db )):
    product_db = db.query( Product ).filter( Product.id == product_id ).first()
    if not product_db:
        raise HTTPException( status_code=404, detail='Product Not Found' )
    db.delete( product_db )
    db.commit()

    return {'message': 'Deleted'}
