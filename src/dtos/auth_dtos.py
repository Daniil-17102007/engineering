from pydantic import BaseModel, Field

class UserRegisterRequest(BaseModel):
    username: str = Field(..., description="Уникальный логин пользователя", examples=["ivan_ivanov"])
    password: str = Field(..., min_length=4, description="Пароль (минимум 4 символа)", examples=["secret123"])

class UserLoginRequest(BaseModel):
    username: str = Field(..., description="Логин пользователя", examples=["ivan_ivanov"])
    password: str = Field(..., description="Пароль", examples=["secret123"])

class UserResponse(BaseModel):
    id: int = Field(..., description="Уникальный ID пользователя", examples=[1])
    username: str = Field(..., description="Логин пользователя", examples=["ivan_ivanov"])
    
    class Config:
        from_attributes = True