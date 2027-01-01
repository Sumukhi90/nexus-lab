from pydantic import BaseModel, Field


class ExperimentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    configuration: dict = Field(default_factory=dict)
    dataset_version: str = Field(default="example-benchmark-v1", max_length=100)
    seed: int | None = Field(default=None, ge=0)
