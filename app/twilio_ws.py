import asyncio
import json
from fastapi import WebSocket, APIRouter, WebSocketDisconnect

router=APIRouter()
@router.websocket("/twilio-stream")
async def twilio_stream(websocket: WebSocket):

    await websocket.accept(subprotocol="audio.sdp")

    print("Twilio Connected")

    audio_queue=asyncio.Queue()

    try:
        while True:
            message=await websocket.receive_text()
            event=json.loads(message)
            event_type=event.get("event","")

            if event_type=="media":
                chunk=event["media"]["payload"]
                await audio_queue.put(chunk)
            elif event_type=="start":
                print("twilio started the call")
            elif event_type=="stop":
                print("twilio stopped the call")
                break
    except WebSocketDisconnect:
        print("Twilio disconnected")
    print("Twilio connection closed")