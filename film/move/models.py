from pydantic import BaseModel
from typing import Optional

class Movietop(BaseModel):
    id: int
    name: str
    cost: int
    director: str
    is_favorite: Optional[bool] = None