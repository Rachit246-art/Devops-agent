# It validates that error_message coming from postman.


from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


# Existing schema: Manual error submission from chatbot
class ErrorLogCreate(BaseModel):

    error_message: str


# CI/CD incident submission from GitHub Actions or Jenkins
class CIIncidentCreate(BaseModel):

    source: Literal["github_actions", "jenkins"] = "github_actions"

    workflow_name: str = Field(min_length=1)
    job_name: str = Field(min_length=1)

    run_id: str = Field(min_length=1)
    run_number: Optional[int] = None

    repository: str = Field(min_length=1)
    branch: str = Field(min_length=1)
    commit_sha: str = Field(min_length=1)

    failed_stage: Optional[str] = None

    error_message: str = Field(min_length=1)

    # Complete pipeline logs captured from CI/CD workflow
    pipeline_logs: Optional[str] = None

    build_url: str = Field(min_length=1)


# Existing response schema
class ErrorLogResponse(BaseModel):

    id: int
    error_message: str
    created_at: datetime
    retrieved_chunks: int
    sources: List[str]
    solution: str

    model_config = ConfigDict(from_attributes=True)
