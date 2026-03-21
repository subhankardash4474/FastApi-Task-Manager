from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TaskSchema(BaseModel):
    title: str = Field(..., min_length=1)
    description: str | None = None
    status: str = Field(..., pattern="^(Pending|Completed)$")

class UserCreateSchema(BaseModel):
    username: str = Field(..., min_length=1, description="Enter the Username")
    useremail: str = Field(..., min_length=1, description="Enter the Email ID")
    password: str = Field(...,min_length=7, description="Enter the desired password Value")

class UserStateChangeSchema(BaseModel):
    username: str = Field(..., min_length=1, description="Enter the Username")
    useremail: str = Field(..., min_length=1, description="Enter the Email ID")

class TokenSchema(BaseModel):
    access_token: str
    token_type: str

class TaskUpdateSchema(BaseModel):
    title: str | None = Field(None, min_length=1)
    description: str | None = None
    status: str | None = Field(None, pattern="^(Pending|Completed)$")

class TaskResponseSchema(BaseModel):
    id: int
    user_id: int
    title: str
    description: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class PaginatedTaskResponse(BaseModel):
    items: list[TaskResponseSchema]
    total: int
    page: int
    limit: int
    pages: int
