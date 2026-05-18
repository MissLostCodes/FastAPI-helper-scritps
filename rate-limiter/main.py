from fastapi import HTTPException
from fastapi import FastAPI, Request , Header
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi import _rate_limit_exceeded_handler


class Settings :
    REDIS_URL = "redis://localhost:6380"

class UserIdentifier:
    @staticmethod # what is thosi decorator why is it used what can it do
    def get_user_id(request: Request) -> str :
        user_id=request.headers.get('X-User-ID') # how do you know e the feild name

        if not user_id :
            raise HTTPException(status_code=401,  # why 401 not 404
                                detail="Missing X-User-ID header")

        return user_id

class RateLimiterService :
    @staticmethod
    def create_limiter () -> Limiter :
        return Limiter (
            key_func = UserIdentifier.get_user_id,
            storage_uri=Settings.REDIS_URL,
        )

class ApplicationFactory:
    @staticmethod
    def create_app() -> FastAPI:
        app = FastAPI( title = "Rate Limiter ")
        limiter = RateLimiterService.create_limiter()
        app.state.limiter = limiter
        app.add_exception_handler(RateLimitExceeded,
                                  _rate_limit_exceeded_handler)
        app.add_middleware(SlowAPIMiddleware)

        @app.get("/") # what is this
        @limiter.limit("5/minute") # what is this
        async def home (request: Request, user_id: str = Header(... , alias="X-User-ID") ): # whats this request and (...)
            """5 req/minute limited """

            return {
                "message" : "Home API",
                "user": user_id,
            }

        @app.get("/heavy") # whats this heavy and why get it
        @limiter.limit("2/minute")
        async def heavy(request: Request, user_id: str = Header(... , alias="X-User-ID")):

            return {
                "message" : "Heavy API",
                "user": user_id,
            }

        @app.get("/premium")
        @limiter.limit("20/minute")
        async def premium(request: Request , user_id: str = Header(... , alias="X-User-ID")):

            return{
                "message" : "Premium API",
                "user": user_id,
            }

        return app #why methods atre defined inside app


app=ApplicationFactory.create_app() #how does this actually work
