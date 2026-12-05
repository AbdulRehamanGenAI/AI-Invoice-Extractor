import json

from google.genai import types

from app.services.long_term_memory import save_memory


def extract_and_save_memories(
    question: str,
    answer: str,
    owner_id: str,
    db
):
    """
    Extract useful long-term memories from a conversation
    and save them to PostgreSQL.
    """

    extraction_prompt = f"""
    You are a long-term memory extraction system.

    Analyze the following conversation.

    USER MESSAGE:
    {question}

    ASSISTANT RESPONSE:
    {answer}

    Identify only useful information that may be relevant
    in future conversations.

    Possible memory categories:
    - preference
    - project_context
    - user_instruction
    - workflow

    Rules:
    1. Extract explicit user preferences and instructions.
    2. Extract stable project context when useful.
    3. Do not extract temporary questions or one-time requests.
    4. Do not treat assistant-generated statements as user facts.
    5. Do not invent information.
    6. Do not store passwords, API keys, or sensitive credentials.
    7. If no useful memory exists, return an empty list.
    8. Return valid JSON only.

    Expected JSON format:

    {{
        "memories": [
            {{
                "memory_type": "preference",
                "memory_key": "report_format",
                "memory_value": "Excel",
                "importance": 4
            }}
        ]
    }}
    """

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=extraction_prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.1
        )
    )

    result = json.loads(response.text)

    memories = result.get("memories", [])

    allowed_types = {
        "preference",
        "project_context",
        "user_instruction",
        "workflow"
    }

    for memory in memories:

        memory_type = memory.get("memory_type")
        memory_key = memory.get("memory_key")
        memory_value = memory.get("memory_value")
        importance = memory.get("importance", 3)

        if memory_type not in allowed_types:
            continue

        if not isinstance(memory_key, str) or not memory_key.strip():
            continue

        if not isinstance(memory_value, str) or not memory_value.strip():
            continue

        if not isinstance(importance, int) or not 1 <= importance <= 5:
            importance = 3

        save_memory(
            db=db,
            owner_id=owner_id,
            memory_type=memory_type,
            memory_key=memory_key,
            memory_value=memory_value,
            importance=importance,
            source="conversation"
        )

    return memories