
import logging

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.schemas.chat import ChatRequest
from app.utils.sse import format_sse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Chat"])


@router.post("/chat")
async def chat(payload: ChatRequest, request: Request):
    answer_generator = getattr(
        request.app.state,
        "answer_generator",
        None,
    )

    if answer_generator is None:
        raise HTTPException(
            status_code=503,
            detail="The chat service is not initialized.",
        )

    try:
        sources, token_stream = await answer_generator.stream_answer(
            question=payload.question,
            domain=payload.domain,
        )

    except Exception:
        logger.exception("Failed to prepare chat response")
        raise HTTPException(
            status_code=500,
            detail="Unable to prepare an answer. Please try again.",
        )

    async def event_stream():
        try:
            yield format_sse("sources", {"sources": sources})

            async for token in token_stream:
                yield format_sse("token", {"content": token})

            yield format_sse("done", {"status": "completed"})

        except Exception:
            logger.exception("Error while streaming chat response")

            yield format_sse(
                "error",
                {"message": "Answer generation failed. Please try again."},
            )

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
