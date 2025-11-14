import asyncio
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.openai_ws import openai_realtime_connection

router = APIRouter()


@router.websocket("/exotel-stream")
async def exotel_stream(websocket: WebSocket):
    """
    Exotel real-time streaming WebSocket handler.
    Exotel sends base64-encoded PCM audio in 'media' events.
    We send AI audio back using Exotel's 'media' frame format.
    """

    await websocket.accept()
    print("🔌 Exotel connected to /exotel-stream")

    audio_queue = asyncio.Queue()

    # -------------------------------------------------
    # For OpenAI: yields audio chunks from Exotel queue
    # -------------------------------------------------
    async def receive_from_exotel():
        while True:
            audio = await audio_queue.get()
            yield audio

    # -------------------------------------------------
    # For OpenAI: sends audio back to Exotel
    # -------------------------------------------------
    async def send_to_exotel(audio_chunk: str):
        """
        Exotel expects:
        {
            "event": "media",
            "data": {
                "audio": "<base64_pcm>"
            }
        }
        """
        await websocket.send_json({
            "event": "media",
            "data": {
                "audio": audio_chunk
            }
        })

    # -------------------------------------------------
    # Continuously read Exotel messages
    # -------------------------------------------------
    async def exotel_listener():
        try:
            while True:
                msg = await websocket.receive_text()
                event = json.loads(msg)

                event_type = event.get("event")

                if event_type == "connected":
                    print("📞 Exotel stream started")

                elif event_type == "media":
                    # audio is under event["data"]["audio"]
                    chunk = event["data"]["audio"]
                    await audio_queue.put(chunk)

                elif event_type == "hangup":
                    print("☎️ Exotel stream ended")
                    break

        except WebSocketDisconnect:
            print("❌ Exotel disconnected")

    # -------------------------------------------------
    # Run listener + OpenAI Realtime concurrently
    # -------------------------------------------------
    listener_task = asyncio.create_task(exotel_listener())
    openai_task = asyncio.create_task(
        openai_realtime_connection(
            send_to_exotel,
            receive_from_exotel,
        )
    )

    await asyncio.gather(listener_task, openai_task)

    print("🔚 Closed Exotel <-> OpenAI audio loop")
