from fastapi import Depends, HTTPException, APIRouter,status
from fastapi_limiter.depends import RateLimiter
from store_app.db.models import UserProfile,  RefreshToken, Cart
from store_app.db.schema import UserProfileSchema
from store_app.db.database import SessionLocal
from typing import List, Optional
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from jose import jwt
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from store_app.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_LIFETIME, REFRESH_TOKEN_LIFETIME
from datetime import datetime, timedelta


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

auth_router = APIRouter(prefix='/auth', tags=['Auth'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_access_token(data: dict, expire_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    exp_schema = datetime.utcnow() + (expire_delta if expire_delta else timedelta(minutes=ACCESS_TOKEN_LIFETIME))
    to_encode.update({'exp': exp_schema})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data:dict):
    return create_access_token(data, expire_delta=timedelta(REFRESH_TOKEN_LIFETIME))

def verify_password(plain_password, password):
    return pwd_context.verify(plain_password, password)

def get_password_hash(password):
    return pwd_context.hash(password)



@auth_router.post('/register', response_model=dict)
async def register(user: UserProfileSchema, db: Session = Depends(get_db)):
    db_user = db.query( UserProfile ).filter( UserProfile.username == user.username ).first()
    if db_user:
        raise HTTPException( status_code=404, detail='Mynday adam bar' )
    hash_password = get_password_hash( user.password )
    user_db = UserProfile(
        first_name=user.first_name,
        last_name=user.last_name,
        username=user.username,
        email=user.email,
        age=user.age,
        phone_number=user.phone_number,
        status=user.status,
        created_date=user.created_date,
        password=hash_password
    )

    db.add( user_db )
    db.commit()
    db.refresh( user_db )


    new_cart = Cart(user_id=user_db.id)
    db.add(new_cart)
    db.commit()

    return {'message': 'Registered'}









@auth_router.post('/login/', dependencies=[Depends(RateLimiter(times=3,seconds=30))])
async def login_user(form_data:OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(UserProfile).filter(UserProfile.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password ):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Tuura emes maalymat')
    access_token = create_access_token({'sub': user.username})
    refresh_token = create_refresh_token({'sub': user.username})
    token_db = RefreshToken(token=refresh_token, user_id=user.id)
    db.add(token_db)
    db.commit()
    return {'access_token': access_token, 'refresh_token': refresh_token, 'token_type': 'bearer'}


@auth_router.post('/logout')
async def logout_user(refresh_token:str, db: Session = Depends(get_db)):
    token_db = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not token_db:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Tuura emes maalymat')
    db.delete(token_db)
    db.commit()
    return {'message': 'Вышли'}


@auth_router.post('/refresh')
async def refresh(refresh_token: str, db: Session = Depends(get_db)):
    token_entry = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not token_entry:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Tuura emes maalymat')
    new_access =create_access_token({'sub': token_entry.user_id})
    return {'access': new_access, 'token_type': 'bearer'}



