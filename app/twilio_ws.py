import asyncio
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.openai_ws import openai_realtime_connection

router = APIRouter()

@router.websocket("/twilio-stream")
async def twilio_stream(websocket: WebSocket):
    """
    Handles Twilio Media Streams WebSocket.
    Twilio sends audio in:
    {
      "event": "media",
      "media": { "payload": "<base64>" }
    }
    We return audio in the same format.
    """
    await websocket.accept()
    print("🔌 Twilio connected to /twilio-stream")

    audio_queue = asyncio.Queue()

    # Feed audio from HR -> OpenAI
    async def receive_from_twilio():
        while True:
            audio = await audio_queue.get()
            yield audio

    # Feed audio from OpenAI -> Twilio
    async def send_to_twilio(audio_chunk: str):
        await websocket.send_json({
            "event": "media",
            "media": {
                "payload": audio_chunk
            }
        })

    # Listener for Twilio messages
    async def twilio_listener():
        try:
            while True:
                msg = await websocket.receive_text()
                event = json.loads(msg)
                event_type = event.get("event")

                if event_type == "start":
                    print("📞 Twilio stream started")

                elif event_type == "media":
                    chunk = event["media"]["payload"]
                    await audio_queue.put(chunk)

                elif event_type == "stop":
                    print("☎️ Twilio stream ended")
                    break

        except WebSocketDisconnect:
            print("❌ Twilio disconnected")

    listener_task = asyncio.create_task(twilio_listener())
    openai_task = asyncio.create_task(
        openai_realtime_connection(
            send_to_twilio,
            receive_from_twilio
        )
    )

    await asyncio.gather(listener_task, openai_task)
    print("🔚 Closed Twilio <-> OpenAI audio loop")
