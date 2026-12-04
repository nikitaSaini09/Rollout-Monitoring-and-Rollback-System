from pydantic import BaseModel, ConfigDict, Field

class FlagCreate(BaseModel):
    name: str
    description: str = ""
    rollout_percentage: float = Field(default=10, ge=0, le=100)

class FlagUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    rollout_percentage: float | None = Field(default=None, ge=0, le=100)

class FlagOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str
    is_enabled: bool
    rollout_percentage: float
