from pydantic import BaseModel
from typing import Optional
from pydantic import BaseModel

class Movietop(BaseModel):
    id: int
    name: str
    cost: int
    director: str
    is_favorite: Optional[bool] = None