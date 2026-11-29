# If we write all database queries directly inside API endpoints, our code becomes difficult to maintain.
# Instead, we keep database operations in the repository layer.
# In our current project, its responsibility is to receive error data and pass it to the repository for database insertion.
# This is where we'll connect SQL Server and RAG.



from pathlib import Path
import sys

from sqlalchemy.orm import Session

from app.error_repository import (
    create_error,
    update_error_solution,
    get_ci_incident
)


# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[3]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# Import existing RAG pipeline
from backend.rag_engine.rag_pipeline import generate_rag_response


def get_solution_text(rag_result: dict) -> str:
    """
    Ensure the LLM response is stored as a string.
    """

    solution = rag_result["solution"]

    if hasattr(solution, "content"):
        solution = solution.content

    return str(solution)


# =====================================================
# EXISTING CHATBOT ERROR PROCESSING
# =====================================================

def save_error(db: Session, error_message: str):

    # Step 1: Save original error in SQL Server
    error_data = {
        "error_message": error_message
    }

    saved_error = create_error(
        db=db,
        error_data=error_data
    )

    # Step 2: Generate solution using existing RAG pipeline
    print("\n========== GENERATING RAG SOLUTION ==========")

    rag_result = generate_rag_response(error_message)

    solution = get_solution_text(rag_result)

    # Step 3: Save generated solution
    updated_error = update_error_solution(
        db=db,
        error_id=saved_error.id,
        solution=solution
    )

    # Step 4: Return response
    return {
        "id": updated_error.id,
        "error_message": updated_error.error_message,
        "created_at": updated_error.created_at,
        "retrieved_chunks": rag_result["retrieved_chunks"],
        "sources": rag_result["sources"],
        "solution": updated_error.solution
    }


# =====================================================
# CI/CD INCIDENT PROCESSING
# =====================================================

def save_ci_incident(db: Session, incident_data: dict):

    # Step 1: Check whether this workflow run already exists
    existing_incident = get_ci_incident(
        db=db,
        source=incident_data["source"],
        run_id=incident_data["run_id"]
    )

    if existing_incident:

        return {
            "id": existing_incident.id,
            "status": "duplicate",
            "message": "This CI/CD incident has already been processed."
        }

    # Step 2: Save incident and complete pipeline logs
    saved_error = create_error(
        db=db,
        error_data=incident_data
    )

    # Step 3: Prepare detailed information for RAG
    error_message = incident_data["error_message"]

    pipeline_logs = incident_data.get("pipeline_logs")

    if pipeline_logs:
        rag_input = (
            f"CI/CD Pipeline Error:\n"
            f"{error_message}\n\n"
            f"Complete Pipeline Logs:\n"
            f"{pipeline_logs}"
        )
    else:
        rag_input = error_message

    # Step 4: Generate solution using RAG
    print("\n========== GENERATING CI/CD RAG SOLUTION ==========")

    rag_result = generate_rag_response(rag_input)

    solution = get_solution_text(rag_result)

    # Step 5: Update solution against the same incident ID
    updated_error = update_error_solution(
        db=db,
        error_id=saved_error.id,
        solution=solution
    )

    # Step 6: Return complete incident analysis
    return {
        "id": updated_error.id,
        "status": "processed",
        "error_message": updated_error.error_message,
        "pipeline_logs": updated_error.pipeline_logs,
        "solution": updated_error.solution,
        "retrieved_chunks": rag_result["retrieved_chunks"],
        "sources": rag_result["sources"]
    }
