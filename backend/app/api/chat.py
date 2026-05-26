from uuid import UUID

from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect,
    Depends,
    Path,
    Query,
)

from app.core.logger import get_logger
from app.core.response_format import ApiResponse
from app.deps import get_chat_service, get_conversation_service, get_session_id
from app.schemas.conversation import ConversationCreate
from app.services.chat import ChatService
from app.services.conversation import ConversationService

logger = get_logger(__name__)
router = APIRouter()


@router.post("/conversations")
def create_conversation(
    body: ConversationCreate,
    session_id: str = Depends(get_session_id),
    conversation_service: ConversationService = Depends(get_conversation_service),
):
    logger.info("Conversation creation requested", session_id=session_id)
    conv = conversation_service.create(session_id=session_id, title=body.title)
    return ApiResponse(success=True, message="Conversation created", data=conv)


@router.get("/conversations")
def list_conversations(
    session_id: str = Depends(get_session_id),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    conversation_service: ConversationService = Depends(get_conversation_service),
):
    logger.info("Conversations list requested", session_id=session_id, limit=limit, offset=offset)
    convs = conversation_service.list(session_id=session_id, limit=limit, offset=offset)
    return ApiResponse(success=True, message="Conversations retrieved", data=convs)


@router.delete("/conversations/{conv_id}")
def delete_conversation(
    conv_id: UUID = Path(...),
    conversation_service: ConversationService = Depends(get_conversation_service),
):
    logger.info("Conversation deletion requested", conv_id=str(conv_id))
    conversation_service.delete(str(conv_id))
    return ApiResponse(success=True, message="Conversation deleted")


@router.get("/conversations/{conv_id}/messages")
def get_chat_history(
    conv_id: UUID = Path(...),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    chat_service: ChatService = Depends(get_chat_service),
):
    logger.info("Chat history requested", conv_id=str(conv_id), limit=limit, offset=offset)
    messages = chat_service.get_history(conv_id, limit=limit, offset=offset)
    logger.debug("Chat history returned", conv_id=str(conv_id), count=len(messages))
    return ApiResponse(success=True, message="Chat history retrieved", data=messages)


@router.websocket("/ws/chat/{conv_id}")
async def websocket_chat(
    websocket: WebSocket,
    conv_id: UUID = Path(...),
    session_id: str = Query(default=""),
    chat_service: ChatService = Depends(get_chat_service),
    conversation_service: ConversationService = Depends(get_conversation_service),
):

    await websocket.accept()
    logger.info("WebSocket connected", conv_id=str(conv_id), session_id=session_id)

    if not conversation_service.verify_ownership(str(conv_id), session_id):
        logger.warning("WebSocket session mismatch", conv_id=str(conv_id), session_id=session_id)
        await websocket.close(code=4003)
        return

    try:

        while True:

            user_message = await websocket.receive_text()
            logger.debug("WebSocket message received", conv_id=str(conv_id))

            async for token in chat_service.process_chat_stream(
                conversation_id=conv_id,
                message=user_message
            ):
                await websocket.send_text(token)

            conversation_service.touch(str(conv_id))

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected", conv_id=str(conv_id))
