from fastapi import APIRouter
from pydantic import BaseModel
from typing import List

router = APIRouter()

class FAQ(BaseModel):
    question: str
    answer: str

# FAQs hardcodeadas para demo
FAQS = [
    FAQ(
        question="¿Cómo crear un hogar?",
        answer="Ve a la sección 'Hogares' y haz clic en 'Crear Hogar'. Luego podrás invitar miembros."
    ),
    FAQ(
        question="¿Cómo asignar tareas?",
        answer="En la sección 'Tareas', crea una nueva tarea y selecciona el miembro asignado."
    )
]

@router.get("/faqs", response_model=List[FAQ])
def get_faqs():
    return FAQS

@router.get("/contact")
def get_contact_info():
    return {
        "email": "soporte@tareapp.com",
        "telefono": "+57 123 456 7890",
        "horario": "Lunes a Viernes 8:00 AM - 6:00 PM"
    }