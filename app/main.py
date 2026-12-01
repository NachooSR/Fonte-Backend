from fastapi import FastAPI

from app.api.routers import auth, roles, users

app = FastAPI()

app.include_router(auth.router)
app.include_router(roles.router)
app.include_router(users.router)


