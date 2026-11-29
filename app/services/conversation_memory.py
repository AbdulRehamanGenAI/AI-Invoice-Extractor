from sqlalchemy.orm import Session
from app.models.conversation import AgentConversation

def save_message(
    db: Session,
    session_id: str,
    role: str,
    message:str
):
    """Save a user or assistant message to the database."""
    conversation=AgentConversation(
        session_id=session_id,
        role=role,
        message=message
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    
def load_conversation(
    db: Session,
    session_id: str,
    limit: int=10
):
    """Load the latest messages for a conversation"""
    messages=(db.query(AgentConversation)
    .filter(AgentConversation.session_id==session_id)
    .order_by(AgentConversation.created_at.desc())
    .limit(limit)
    .all())
    # Reverse so messages are returned oldest to newest
    messages.reverse()
    return [
        {
            "role":message.role,
            "message":message.message
        }
        for message in messages
    ]