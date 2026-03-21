
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from starlette.status import HTTP_200_OK, HTTP_201_CREATED, HTTP_404_NOT_FOUND, HTTP_500_INTERNAL_SERVER_ERROR

from database import DatabaseConnection
from logger import setup_logging
from model import TaskManager, User
from readyaml import RYS
from schema import PaginatedTaskResponse, TaskResponseSchema, TaskSchema, TaskUpdateSchema
from services.auth_service import get_current_user

properties = RYS.readyamlcontent()
logger = setup_logging(__name__)
router = APIRouter()
dbcon = DatabaseConnection()


@router.post(
    properties["systemInfo"]["API"]["Endpoints"]["CreateTask"],
    status_code=HTTP_201_CREATED,
    response_model=TaskResponseSchema,
    tags=["Task"],
    summary="Create Task API",
    description="Creates a new task for the authenticated user"
)
async def create_task(payload: TaskSchema, current_user: User = Depends(get_current_user),db: Session = Depends(dbcon.get_db)):
    try:
        logger.info(f"Creating task for user: {current_user.username}")
        new_task = TaskManager(user_id=current_user.id, title=payload.title,description=payload.description,status=payload.status)
        db.add(new_task)
        db.flush()
        logger.info(f"Task created with id: {new_task.id} for user: {current_user.username}")
        return new_task
    except Exception as e:
        logger.error(f"Error occurred while creating task: {e}")
        return JSONResponse(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Internal Server Error", "details": str(e)})


@router.get(
    properties["systemInfo"]["API"]["Endpoints"]["GetAllTasks"],
    status_code=HTTP_200_OK,
    response_model=PaginatedTaskResponse,
    tags=["Task"],
    summary="Get All Task API",
    description="Gets all tasks for the authenticated user with optional filtering, sorting, and pagination"
)
async def get_all_tasks(
    status: str | None = None,
    page: int = 1,
    limit: int = 10,
    sort_by: str = "created_at",
    order: str = "desc",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(dbcon.get_db)
):
    try:
        logger.info(f"Getting tasks for user: {current_user.username} (status={status}, page={page}, limit={limit})")
        query = db.query(TaskManager).filter(TaskManager.user_id == current_user.id)

        if status:
            query = query.filter(TaskManager.status == status)

        sort_column = getattr(TaskManager, sort_by, TaskManager.created_at)
        if order == "asc":
            query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(sort_column.desc())

        total = query.count()
        tasks = query.offset((page - 1) * limit).limit(limit).all()
        pages = (total + limit - 1) // limit

        logger.info(f"Fetched {len(tasks)} of {total} tasks for user: {current_user.username}")
        return PaginatedTaskResponse(items=tasks, total=total, page=page, limit=limit, pages=pages)
    except Exception as e:
        logger.error(f"Error occurred while fetching all tasks: {e}")
        return JSONResponse(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Internal Server Error", "details": str(e)})


@router.get(
    properties["systemInfo"]["API"]["Endpoints"]["GetTaskById"],
    status_code=HTTP_200_OK,
    response_model=TaskResponseSchema,
    tags=["Task"],
    summary="Get Task By Id API",
    description="Gets the task by Task ID for the authenticated user"
)
async def get_task_by_id(task_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(dbcon.get_db)):
    try:
        logger.info(f"Fetching task with id: {task_id} for user: {current_user.username}")
        task = db.query(TaskManager).filter(TaskManager.id == task_id, TaskManager.user_id == current_user.id).first()
        if task:
            return task
        else:
            logger.warning(f"Task with id: {task_id} not found for user: {current_user.username}")
            return JSONResponse(
                status_code=HTTP_404_NOT_FOUND,
                content={"error": f"Task with id {task_id} not found"})
    except Exception as e:
        logger.error(f"Error occurred while fetching task with id {task_id}: {e}")
        return JSONResponse(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Internal Server Error", "details": str(e)})

@router.put(
    properties["systemInfo"]["API"]["Endpoints"]["UpdateTask"],
    status_code=HTTP_200_OK,
    response_model=TaskResponseSchema,
    tags=["Task"],
    summary="Update Task By Id API",
    description="Update the task by Task ID for the authenticated user")
async def update_task_by_id(task_id: int, payload: TaskUpdateSchema, current_user: User = Depends(get_current_user),db: Session = Depends(dbcon.get_db)):
    try:
        logger.info(f"Updating task with id: {task_id} for user: {current_user.username}")
        task = db.query(TaskManager).filter(TaskManager.id == task_id, TaskManager.user_id == current_user.id).first()
        if not task:
            logger.warning(f"Task with id: {task_id} not found for user: {current_user.username}")
            return JSONResponse(
                status_code=HTTP_404_NOT_FOUND,
                content={"error": f"Task with id {task_id} not found"})

        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)

        db.flush()
        logger.info(f"Task with id: {task_id} updated for user: {current_user.username}")
        return task
    except Exception as e:
        logger.error(f"Error occurred while updating task with id {task_id}: {e}")
        return JSONResponse(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Internal Server Error", "details": str(e)})


@router.delete(
    properties["systemInfo"]["API"]["Endpoints"]["DeleteTask"],
    status_code=HTTP_200_OK,
    tags=["Task"],
    summary="Delete Task By Id API",
    description="Deletes the task by Task ID for the authenticated user")
async def delete_task_by_id(task_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(dbcon.get_db)):
    try:
        logger.info(f"Deleting task with id: {task_id} for user: {current_user.username}")
        task = db.query(TaskManager).filter(TaskManager.id == task_id, TaskManager.user_id == current_user.id).first()
        if not task:
            logger.warning(f"Task with id: {task_id} not found for user: {current_user.username}")
            return JSONResponse(
                        status_code=HTTP_404_NOT_FOUND,
                        content={"error": f"Task with id {task_id} not found"})

        db.delete(task)
        logger.info(f"Task with id: {task_id} deleted for user: {current_user.username}")
        return {"message": f"Task with id {task_id} deleted successfully"}
    except Exception as e:
        logger.error(f"Error occurred while deleting task with id {task_id}: {e}")
        return JSONResponse(
                        status_code=HTTP_500_INTERNAL_SERVER_ERROR,
                        content={"error": "Internal Server Error", "details": str(e)})
