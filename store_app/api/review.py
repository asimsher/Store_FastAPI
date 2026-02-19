from fastapi import Depends, HTTPException, APIRouter
from store_app.db.models import Review
from store_app.db.schema import ReviewSchema
from store_app.db.database import SessionLocal
from typing import List
from sqlalchemy.orm import Session


review_router = APIRouter(prefix='/review', tags=['Review'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@review_router.post('/', response_model=ReviewSchema)
async def review_create(review: ReviewSchema, db: Session = Depends(get_db)):
    review_db = Review(**review.dict())
    db.add(review_db)
    db.commit()
    db.refresh(review_db)
    return review_db


@review_router.get('/', response_model=List[ReviewSchema])
async def review_list(db: Session = Depends(get_db)):
    return db.query(Review).all()


@review_router.get('/{review_id}', response_model=ReviewSchema)
async def review_detail(review_id: int, db: Session = Depends(get_db)):
    review_db = db.query(Review).filter(Review.id == review_id).first()
    if not review_db:
        raise HTTPException(status_code=404, detail='Review Not Found')
    return review_db


@review_router.put('/{review_id}', response_model=dict)
async def review_update(review: ReviewSchema, review_id: int,
                         db: Session = Depends(get_db)):
    review_db = db.query(Review).filter(Review.id == review_id).first()
    if not review_db:
        raise HTTPException(status_code=404, detail='Review Not Found')
    for review_key, review_value in review.dict().items():
        setattr(review_db, review_key, review_value)

    db.commit()
    db.refresh(review_db)
    return {'message': 'Updated'}


@review_router.delete('/{review_id}', response_model=dict)
async def review_delete(review_id: int,
                         db: Session = Depends(get_db)):
    review_db = db.query(Review).filter(Review.id == review_id).first()
    if not review_db:
        raise HTTPException(status_code=404, detail='Review Not Found')
    db.delete(review_db)
    db.commit()

    return {'message': 'Deleted'}
