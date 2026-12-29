"""HTTP entry point for read-only diagnostics."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="DevPilot")


class DiagnoseRequest(BaseModel):
    # TODO: Trim whitespace, reject blank questions and forbid extra fields.
    question: str


class DiagnoseResponse(BaseModel):
    answer: str


@app.post("/diagnose", response_model=DiagnoseResponse)
def post_diagnose(request: DiagnoseRequest) -> DiagnoseResponse:
    # TODO: Call backend.diagnosis.diagnose with the project's settings.
    raise HTTPException(status_code=501, detail="Diagnosis endpoint not implemented")
