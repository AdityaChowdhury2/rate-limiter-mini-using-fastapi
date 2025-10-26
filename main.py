from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import time

app = FastAPI()

# in-memory storage for requests log
requests_log = {}

LIMIT = 5 # max requests per TIME_WINDOW
TIME_WINDOW = 60 # time window in seconds

@app.middleware("http")
async def rate_limit(request: Request, call_next):
    # get client ip
    client_ip = request.client.host
    now = time.time()

    # Initialize list if not present
    timestamps = requests_log.get(client_ip, [])
    print(timestamps)

    # Keep only timestamps within the last 60s
    timestamps = [t for t in timestamps if now - t < TIME_WINDOW]

    # Check limit BEFORE adding
    if len(timestamps) >= LIMIT:
        return JSONResponse(
            status_code=429,
            content={"error": "Too Many Requests: Try again later."}
        )

    # Log new timestamp
    timestamps.append(now)
    requests_log[client_ip] = timestamps

    # Continue
    response = await call_next(request)
    return response

# test endpoint
@app.get("/")
async def root():
    return JSONResponse(status_code=200, content={"message": "Hello, World!"})



