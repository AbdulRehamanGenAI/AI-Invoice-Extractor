from sqlalchemy.orm import Session

from app.models.conversation import AgentLongTermMemory


# 1. Save or update a memory
def save_memory(
    db: Session,
    owner_id: str,
    memory_type: str,
    memory_key: str,
    memory_value: str,
    importance: int = 3,
    source: str = "conversation"
):

    memory = (
        db.query(AgentLongTermMemory)
        .filter(
            AgentLongTermMemory.owner_id == owner_id,
            AgentLongTermMemory.memory_key == memory_key
        )
        .first()
    )

    if memory:

        memory.memory_type = memory_type
        memory.memory_value = memory_value
        memory.importance = importance
        memory.source = source
        memory.is_active = True

    else:

        memory = AgentLongTermMemory(
            owner_id=owner_id,
            memory_type=memory_type,
            memory_key=memory_key,
            memory_value=memory_value,
            importance=importance,
            source=source,
            is_active=True
        )

        db.add(memory)

    db.commit()
    db.refresh(memory)

    return memory


# 2. Retrieve all active memories for an owner
def get_memories(
    db: Session,
    owner_id: str,
    limit: int = 50
):

    memories = (
        db.query(AgentLongTermMemory)
        .filter(
            AgentLongTermMemory.owner_id == owner_id,
            AgentLongTermMemory.is_active == True
        )
        .order_by(
            AgentLongTermMemory.importance.desc(),
            AgentLongTermMemory.updated_at.desc()
        )
        .limit(limit)
        .all()
    )

    return [
        {
            "memory_type": memory.memory_type,
            "memory_key": memory.memory_key,
            "memory_value": memory.memory_value,
            "importance": memory.importance
        }
        for memory in memories
    ]


# 3. Update an existing memory
def update_memory(
    db: Session,
    owner_id: str,
    memory_key: str,
    new_value: str
):

    memory = (
        db.query(AgentLongTermMemory)
        .filter(
            AgentLongTermMemory.owner_id == owner_id,
            AgentLongTermMemory.memory_key == memory_key,
            AgentLongTermMemory.is_active == True
        )
        .first()
    )

    if not memory:
        return None

    memory.memory_value = new_value

    db.commit()
    db.refresh(memory)

    return memory


# 4. Deactivate a memory
def deactivate_memory(
    db: Session,
    owner_id: str,
    memory_key: str
):

    memory = (
        db.query(AgentLongTermMemory)
        .filter(
            AgentLongTermMemory.owner_id == owner_id,
            AgentLongTermMemory.memory_key == memory_key,
            AgentLongTermMemory.is_active == True
        )
        .first()
    )

    if not memory:
        return False

    memory.is_active = False

    db.commit()

    return True