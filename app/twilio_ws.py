import asyncio
import json
from fastapi import WebSocket, APIRouter, WebSocketDisconnect
from openai_ws import openai_realtime_connection

router=APIRouter()
@router.websocket("/twilio-stream")
async def twilio_stream(websocket: WebSocket):

    await websocket.accept(subprotocol="audio.sdp")

    print("Twilio Connected")

    audio_queue=asyncio.Queue()

    async def receive_from_twilio():
        while True:
            chunk=await audio_queue.get()
            yield chunk


    async def send_to_twilio(audio_chunk):        
        await websocket.send_json({
            "event":"media",
            "media":{"payload":audio_chunk},
        })

    async def twilio_listener():
        try:
            while True:
                message=await websocket.receive_text()
                event=json.loads(message)
                event_type=event.get("event")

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
    
    listener_task=asyncio.create_task(twilio_listener())
    openai_task=asyncio.create_task(openai_realtime_connection(send_to_twilio=send_to_twilio,receive_from_twilio=receive_from_twilio))
    await asyncio.gather(listener_task,openai_task)
    print("Twilio connection closed")