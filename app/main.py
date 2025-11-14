from fastapi import FastAPI
from twilio_ws import router as twilio_router

app = FastAPI()

@app.get("/")
def root():
    return {"status": "Voice CV Agent is running"}

# Register Twilio routes
app.include_router(twilio_router)
