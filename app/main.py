from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth_routes, user_routes, household_routes, task_routes, stats_routes
from app.database.database import engine, Base

# Crear tablas
Base.metadata.create_all(bind=engine)

app = FastAPI(title="TareApp API", version="1.0.0")

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir rutas
app.include_router(auth_routes.router, prefix="/auth", tags=["authentication"])
app.include_router(user_routes.router, prefix="/users", tags=["users"])
app.include_router(household_routes.router, prefix="/households", tags=["households"])
app.include_router(task_routes.router, prefix="/tasks", tags=["tasks"])
app.include_router(stats_routes.router, prefix="/stats", tags=["statistics"])

@app.get("/")
async def root():
    return {"message": "Bienvenido a TareApp API"}