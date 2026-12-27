from fastapi import FastAPI 

from ping.routes import health

app = FastAPI()
app.include_router(health.router)
