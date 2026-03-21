import os
from datetime import UTC, datetime, timedelta
from typing import Annotated

import bcrypt as bc
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from starlette.status import HTTP_401_UNAUTHORIZED

from database import DatabaseConnection
from logger import setup_logging
from model import User

load_dotenv()
logger = setup_logging(__name__)
dbcon = DatabaseConnection()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/access-token")

JWT_SECRET = os.environ.get("JWT_SECRET_KEY")
JWT_ALGORITHM = os.environ.get("JWT_ALGORITHM", "HS256")
JWT_EXPIRY = int(os.environ.get("JWT_EXPIRY_MINUTES", 60))


def generate_hashed_password(password: str) -> str:
    return bc.hashpw(password.encode("utf-8"), bc.gensalt()).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bc.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

def authenticate_user(username: str, password: str, db: Session) -> User | None:
    user = db.query(User).filter(User.username == username).first()
    if not user:
        logger.warning(f"Login failed: user '{username}' not found in database")
        return None
    if not user.is_active:
        logger.warning(f"Login failed: user '{username}' account is deactivated")
        return None
    if not verify_password(password, user.hashed_password):
        logger.warning(f"Login failed: password mismatch for user '{username}'")
        return None
    return user


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(UTC) + timedelta(minutes=JWT_EXPIRY)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(dbcon.get_db)]
) -> User:
    credentials_exception = HTTPException(
        status_code=HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        username: str | None = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    if not user.is_active:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="User account is deactivated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    logger.debug(f"Authenticated user: {user.username}")
    return user
