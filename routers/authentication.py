from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from starlette.status import (
    HTTP_200_OK,
    HTTP_201_CREATED,
    HTTP_400_BAD_REQUEST,
    HTTP_401_UNAUTHORIZED,
    HTTP_404_NOT_FOUND,
    HTTP_409_CONFLICT,
    HTTP_500_INTERNAL_SERVER_ERROR,
)

from database import DatabaseConnection
from logger import setup_logging
from model import User
from readyaml import RYS
from schema import TokenSchema, UserCreateSchema, UserStateChangeSchema
from services.auth_service import authenticate_user, create_access_token, generate_hashed_password

router = APIRouter()
dbcon = DatabaseConnection()
logger = setup_logging(__name__)
properties = RYS.readyamlcontent()


@router.post(
    properties["systemInfo"]["API"]["Endpoints"]["CreateUser"],
    status_code=HTTP_201_CREATED,
    tags=["Authentication"],
    summary="Create User API",
    description="This endpoint is used to create a new user in the User database"
)
async def create_user(payload: UserCreateSchema, db: Session = Depends(dbcon.get_db)):
    try:
        logger.info(f"Creating User for Username: {payload.username} and email: {payload.useremail}")
        existing_user = db.query(User).filter(
            User.username == payload.username,
            User.email == payload.useremail
        ).first()

        if existing_user:
            if existing_user.is_active:
                logger.warning("Username and email already exist")
                return JSONResponse(
                    status_code=HTTP_409_CONFLICT,
                    content={"error": "User already exists", "details": "Please try with a unique username/email."})
            else:
                logger.warning("Username and email exist but account is deactivated")
                return JSONResponse(
                    status_code=HTTP_400_BAD_REQUEST,
                    content={"error": "User exists but inactive", "details": "Please reactivate the user."})

        new_user = User(
            username=payload.username,
            email=payload.useremail,
            hashed_password=generate_hashed_password(payload.password)
        )
        db.add(new_user)
        db.flush()
        logger.info(f"User created with id: {new_user.id}")
        return JSONResponse(
            status_code=HTTP_201_CREATED,
            content={"message": "User created successfully", "user_id": new_user.id})

    except Exception as e:
        logger.error(f"Error occurred while calling Create User API: {e}")
        return JSONResponse(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Internal Server Error", "details": str(e)})


@router.post(
    properties["systemInfo"]["API"]["Endpoints"]["ActivateUser"],
    status_code=HTTP_200_OK,
    tags=["Authentication"],
    summary="Activate User API",
    description="This endpoint is used to activate a deactivated user"
)
async def activate_user(payload: UserStateChangeSchema, db: Session = Depends(dbcon.get_db)):
    try:
        logger.info(f"Activating User: {payload.username}, Email: {payload.useremail}")
        user = db.query(User).filter(
            User.username == payload.username,
            User.email == payload.useremail
        ).first()

        if not user:
            logger.warning(f"User {payload.username} does not exist")
            return JSONResponse(
                status_code=HTTP_404_NOT_FOUND,
                content={"error": f"User {payload.username} doesn't exist", "details": "Try creating the user first"})

        if user.is_active:
            return JSONResponse(
                status_code=HTTP_200_OK,
                content={"message": f"User {payload.username} is already active"})

        user.is_active = True
        return JSONResponse(
            status_code=HTTP_200_OK,
            content={"message": f"User {payload.username} activated successfully"})

    except Exception as e:
        logger.error(f"Error occurred while calling Activate User API: {e}")
        return JSONResponse(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Internal Server Error", "details": str(e)})


@router.post(
    properties["systemInfo"]["API"]["Endpoints"]["DeactivateUser"],
    status_code=HTTP_200_OK,
    tags=["Authentication"],
    summary="Deactivate User API",
    description="This endpoint is used to deactivate an existing user"
)
async def deactivate_user(payload: UserStateChangeSchema, db: Session = Depends(dbcon.get_db)):
    try:
        logger.info(f"Deactivating User: {payload.username}, Email: {payload.useremail}")
        user = db.query(User).filter(
            User.username == payload.username,
            User.email == payload.useremail
        ).first()

        if not user:
            logger.warning(f"User {payload.username} does not exist")
            return JSONResponse(
                status_code=HTTP_404_NOT_FOUND,
                content={"error": f"User {payload.username} doesn't exist", "details": "Try creating the user first"})

        if not user.is_active:
            return JSONResponse(
                status_code=HTTP_200_OK,
                content={"message": f"User {payload.username} is already deactivated"})

        user.is_active = False
        return JSONResponse(
            status_code=HTTP_200_OK,
            content={"message": f"User {payload.username} deactivated successfully"})

    except Exception as e:
        logger.error(f"Error occurred while calling Deactivate User API: {e}")
        return JSONResponse(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Internal Server Error", "details": str(e)})


@router.post(
    properties["systemInfo"]["API"]["Endpoints"]["LoginToken"],
    status_code=HTTP_200_OK,
    response_model=TokenSchema,
    tags=["Authentication"],
    summary="Login / Access Token API",
    description="Validates user credentials and returns a JWT access token"
)
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Session = Depends(dbcon.get_db)
):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(data={"sub": user.username, "id": user.id})
    logger.info(f"Access token generated for user: {user.username}")
    return {"access_token": token, "token_type": "bearer"}
