from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health", summary="Verificar disponibilidad del servicio")
def health_check():
    return {"status": "ok"}
