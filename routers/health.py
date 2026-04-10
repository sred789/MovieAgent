from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def root():
    return {"message": "AI lab running"}


@router.get("/health")
def health():
    return {"status": "ok"}