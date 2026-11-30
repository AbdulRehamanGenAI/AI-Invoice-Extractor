from sqlalchemy import Column, Integer,Text,String,DateTime , func, Boolean, UniqueConstraint
from app.db.session import Base

class AgentConversation(Base):
    __tablename__="agent_conversations"
    id=Column(Integer,primary_key=True,index=True)
    session_id=Column(String(100),nullable=False,index=True)
    role=Column(String(20),nullable=False)
    message=Column(Text,nullable=False)
    created_at=Column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    

class AgentLongTermMemory(Base):

    __tablename__ = "agent_long_term_memories"

    __table_args__ = (
        UniqueConstraint(
            "owner_id",
            "memory_key",
            name="uq_owner_memory_key"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    owner_id = Column(String(100), nullable=False, index=True)

    memory_type = Column(String(50), nullable=False)

    memory_key = Column(String(200), nullable=False)

    memory_value = Column(Text, nullable=False)

    source = Column(
        String(50),
        nullable=False,
        default="conversation"
    )

    importance = Column(
        Integer,
        nullable=False,
        default=3
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    