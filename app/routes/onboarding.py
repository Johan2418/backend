from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from typing import Dict, Any, List, Optional
from app.core.supabase_client import get_supabase_client, get_supabase_admin_client
from app.core.security import get_current_user

router = APIRouter(
    prefix="/onboarding",
    tags=["Onboarding"],
    responses={404: {"description": "No encontrado"}}
)

@router.get("/status")
async def onboarding_status(
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:
    """Retorna el estado del onboarding para el usuario actual."""
    return {
        "onboarding_completado": current_user.get("onboarding_completado", False),
        "hora_dormir": current_user.get("hora_dormir"),
        "hora_levantar": current_user.get("hora_levantar"),
        "objetivos": current_user.get("objetivos", [])
    }

class OnboardingCompletePayload(Dict[str, Any]):
    pass

@router.post("/complete", status_code=status.HTTP_200_OK)
async def complete_onboarding(
    payload: Dict[str, Any],
    current_user: Dict[str, Any] = Depends(get_current_user),
    client: Client = Depends(get_supabase_client)
) -> Dict[str, Any]:
    """
    Marca el onboarding como completado y guarda datos básicos.
    Espera payload con: horaDormir, horaLevantar, objetivos (lista), habitos (opcional para autogenerar).
    """
    try:
        user_id = current_user.get("id")
        if not user_id:
            raise HTTPException(status_code=400, detail="Usuario inválido")

        hora_dormir = payload.get("horaDormir")
        hora_levantar = payload.get("horaLevantar")
        objetivos: List[str] = payload.get("objetivos", [])
        habitos: List[Dict[str, Any]] = payload.get("habitos", [])

        update_data = {
            "onboarding_completado": True,
            "hora_dormir": hora_dormir,
            "hora_levantar": hora_levantar,
            "objetivos": objetivos
        }

        # Actualizar datos de usuario (RLS permite update del propio usuario)
        client.table("users").update(update_data).eq("id", user_id).execute()

        # Autogenerar hábitos iniciales (si se envían)
        created_habits = []
        for h in habitos:
            try:
                habit_payload = {
                    "user_id": user_id,
                    "nombre": h.get("nombre"),
                    "descripcion": h.get("descripcion", ""),
                    "frecuencia": "diario",
                    "objetivo_dias": h.get("objetivoDiario", 30),
                    "activo": True,
                    "icono": h.get("icono", "⭐"),
                    "color": h.get("color", "#4CAF50"),
                    "fecha_inicio": "NOW()"
                }
                print(f"🔍 Creating habit: {habit_payload}")
                result = client.table("habito").insert(habit_payload).execute()
                # Crear racha inicial
                if result.data:
                    habito_id = result.data[0]["id"]
                    racha_data = {
                        "habito_id": habito_id,
                        "dias_consecutivos": 0,
                        "fecha_inicio": date.today().isoformat(),
                        "activa": True
                    }
                    client.table("racha").insert(racha_data).execute()
                print(f"✅ Habit created: {result.data}")
                created_habits.append(result.data[0] if result.data else habit_payload)
            except Exception as eh:
                # Continuar con los demás hábitos aunque falle uno
                print(f"⚠️ Error creando hábito inicial: {eh}")
                import traceback
                print(traceback.format_exc())

        return {
            "message": "Onboarding completado",
            "onboarding_completado": True,
            "created_habits": created_habits
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al completar onboarding: {str(e)}"
        )
