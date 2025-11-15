from fastapi import FastAPI, Response
from app.exotel_ws import router as exotel_router
from app.twilio_ws import router as twilio_router

app = FastAPI()


@app.get("/")
def home():
    return {"status": "Voice CV Agent (Exotel) is running"}


# @app.post("/exotel/answer")
# async def exotel_answer():
#     """
#     Exotel calls this URL when someone calls your Exotel number.
#     We respond with ExoML that tells Exotel where to stream the audio.
#     """

#     exoml = """
#     <Response>
#         <StartStream>
#             <StreamUrl>wss://YOUR_DOMAIN/exotel-stream</StreamUrl>
#         </StartStream>
#     </Response>
#     """

#     return Response(content=exoml, media_type="application/xml")

@app.post("/twilio/answer")
async def twilio_answer():
    """
    Twilio hits this URL when someone calls your Twilio number.
    We return TwiML that starts a media stream to our WebSocket.
    """
    twiml = """
    <Response>
        <Start>
            <Stream url="wss://YOUR_DOMAIN/twilio-stream" />
        </Start>
    </Response>
    """
    return Response(content=twiml, media_type="application/xml")

# Include WebSocket routes
# app.include_router(exotel_router)
app.include_router(twilio_router)