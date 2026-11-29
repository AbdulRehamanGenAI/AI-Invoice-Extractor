from sqlalchemy import Column, Integer,Text,String,DateTime , func
from app.db.session import Base

class AgentConversation(Base):
    __tablename__="agent_conversations"
    id=Column(Integer,primary_key=True,index=True)
    session_id=Column(String(100),nullable=False,index=True)
    role=Column(String(20),nullable=False)
    message=Column(Text,nullable=False)
    created_at=Column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    
    
    