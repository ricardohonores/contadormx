import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user, get_optional_user
from database.config import get_db
from models.conversation import ChatConversation, ChatMessage
from models.user import User
from schemas.chat import ChatRequest, ChatResponse
from services.rag_chain_service import chat_with_rag

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """Envia una pregunta al chatbot fiscal RAG."""
    # Obtener o crear conversacion
    conversation_id = request.conversation_id
    conversation = None

    if conversation_id and user:
        conversation = (
            db.query(ChatConversation)
            .filter(
                ChatConversation.id == conversation_id,
                ChatConversation.user_id == user.id,
            )
            .first()
        )

    if conversation is None and user:
        conversation = ChatConversation(
            user_id=user.id,
            titulo=request.message[:100],
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        conversation_id = str(conversation.id)
    elif conversation_id is None:
        conversation_id = str(uuid.uuid4())

    # Obtener historial de conversacion
    history = []
    if conversation:
        messages = (
            db.query(ChatMessage)
            .filter(ChatMessage.conversation_id == conversation.id)
            .order_by(ChatMessage.created_at.desc())
            .limit(6)
            .all()
        )
        history = [
            {"role": m.role, "content": m.content}
            for m in reversed(messages)
        ]

    # Obtener contexto del usuario
    tipo_persona = "fisica"
    regimen = "general"
    if user:
        tipo_persona = user.tipo_persona or "fisica"
        regimen = user.regimen_fiscal or "general"
    if request.context:
        tipo_persona = request.context.get("tipo_persona", tipo_persona)
        regimen = request.context.get("regimen", regimen)

    # Generar respuesta con RAG
    result = await chat_with_rag(
        message=request.message,
        tipo_persona=tipo_persona,
        regimen=regimen,
        conversation_history=history,
    )

    # Guardar mensajes en DB
    if conversation:
        user_msg = ChatMessage(
            conversation_id=conversation.id,
            role="user",
            content=request.message,
        )
        assistant_msg = ChatMessage(
            conversation_id=conversation.id,
            role="assistant",
            content=result["response"],
            rag_sources={"sources": result["sources"], "chunks": result["rag_chunks_used"]},
            llm_provider=result["llm_provider"],
            latency_seconds=result["latency_seconds"],
        )
        db.add(user_msg)
        db.add(assistant_msg)
        conversation.total_messages += 2
        db.commit()

    return ChatResponse(
        response=result["response"],
        conversation_id=conversation_id,
        sources=result["sources"],
        rag_chunks_used=result["rag_chunks_used"],
        latency_seconds=result["latency_seconds"],
        llm_provider=result["llm_provider"],
    )


@router.get("/conversations")
async def list_conversations(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Lista las conversaciones del usuario."""
    conversations = (
        db.query(ChatConversation)
        .filter(ChatConversation.user_id == user.id)
        .order_by(ChatConversation.updated_at.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": str(c.id),
            "titulo": c.titulo,
            "total_messages": c.total_messages,
            "created_at": c.created_at.isoformat(),
            "updated_at": c.updated_at.isoformat() if c.updated_at else None,
        }
        for c in conversations
    ]


@router.get("/history/{conversation_id}")
async def get_conversation_history(
    conversation_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Obtiene el historial de mensajes de una conversacion."""
    conversation = (
        db.query(ChatConversation)
        .filter(
            ChatConversation.id == conversation_id,
            ChatConversation.user_id == user.id,
        )
        .first()
    )
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversacion no encontrada")

    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.conversation_id == conversation.id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
    return {
        "conversation_id": str(conversation.id),
        "titulo": conversation.titulo,
        "messages": [
            {
                "role": m.role,
                "content": m.content,
                "sources": m.rag_sources.get("sources", []) if m.rag_sources else [],
                "llm_provider": m.llm_provider,
                "created_at": m.created_at.isoformat(),
            }
            for m in messages
        ],
    }
