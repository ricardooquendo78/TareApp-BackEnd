from sqlmodel import SQLModel, create_engine, Session
import os

# Crear directorio database si no existe
os.makedirs("database", exist_ok=True)

# Configurar base de datos SQLite
sqlite_url = "sqlite:///database/tareapp.db"
engine = create_engine(sqlite_url, echo=True)

def create_db_and_tables():
    # Importar todos los modelos aquí para que SQLModel los registre
    from models.auth_models import User, PasswordResetToken
    from models.household_model import Household, HouseholdInvitation
    from models.task_model import Task
    from models.stat_model import UserStats, HouseholdStats
    
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session