from fastapi import FastAPI 

from ping.routes import health
from ping.routes import auth
from ping.routes import projects

app = FastAPI()
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(projects.router)
