from pydantic import BaseModel, constr

class UserCreate(BaseModel):
    name: constr(min_length=1)
    email: constr(min_length=5)
    password: constr(min_length=8)

class UserLogin(BaseModel):
    name: str | None = None
    email: constr(min_length=5)
    password: constr(min_length=8)
