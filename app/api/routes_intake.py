import secrets
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.models import IntakeToken, IntakeSubmission
from app.schemas import IntakeTokenCreate, IntakeTokenResponse, IntakeSubmit, IntakeSubmitResponse
from app.services.llm.openai_client import get_llm_client
import json

router = APIRouter(prefix="/intake", tags=["intake"])


@router.post("/tokens", response_model=IntakeTokenResponse)
def create_intake_token(
    patient_id: int = Query(...),
    appointment_id: int = Query(None),
    db: Session = Depends(get_db)
):
    """Generate secure intake token."""
    token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(days=3)
    
    db_token = IntakeToken(
        token=token,
        patient_id=patient_id,
        appointment_id=appointment_id,
        expires_at=expires_at,
        used=False
    )
    db.add(db_token)
    db.commit()
    db.refresh(db_token)
    
    return IntakeTokenResponse(token=token, expires_at=expires_at)


@router.post("/{token}/submit", response_model=IntakeSubmitResponse)
def submit_intake(token: str, submission: IntakeSubmit, db: Session = Depends(get_db)):
    """Submit intake form and get LLM summary."""
    db_token = db.query(IntakeToken).filter(IntakeToken.token == token).first()
    if not db_token:
        raise HTTPException(status_code=404, detail="Token not found")
    
    if db_token.used:
        raise HTTPException(status_code=400, detail="Token already used")
    
    if db_token.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Token expired")
    
    # Save submission
    answers_json = json.dumps(submission.answers)
    db_submission = IntakeSubmission(
        token_id=db_token.id,
        answers_json=answers_json
    )
    db.add(db_submission)
    
    # Mark token as used
    db_token.used = True
    
    # Get LLM summary
    llm_client = get_llm_client()
    summary = llm_client.summarize(submission.answers)
    db_submission.summary_json = json.dumps(summary.model_dump())
    
    db.commit()
    db.refresh(db_submission)
    
    return IntakeSubmitResponse(ok=True, summary=summary)
