from pydantic import BaseModel

class ProjectCreate(BaseModel):
    name: str
    requirements: str


class ProjectResponse(BaseModel):
    id: int
    name: str
    requirements: str

    class Config:
        from_attributes = True

