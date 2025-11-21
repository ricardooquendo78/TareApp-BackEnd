from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.database import create_db_and_tables
from routes import auth_routes, user_routes, household_routes, task_routes, stat_routes
from routes.help_routes import router as help_routes

app = FastAPI(
    title="TareApp API",
    description="Backend para la aplicación de gestión de tareas del hogar",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir rutas
app.include_router(auth_routes.router, prefix="/auth", tags=["Autenticación"])
app.include_router(user_routes.router, prefix="/users", tags=["Usuarios"])
app.include_router(household_routes.router, prefix="/households", tags=["Hogares"])
app.include_router(task_routes.router, prefix="/tasks", tags=["Tareas"])
app.include_router(stat_routes.router, prefix="/stats", tags=["Estadísticas"])
app.include_router(help_routes, prefix="/help", tags=["Ayuda"])

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.get("/")
def read_root():
    return {"message": "Bienvenido a TareApp API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)