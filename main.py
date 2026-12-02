import hashlib
import re
import secrets
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

RFC_PATTERN = re.compile(r"^[A-Z0-9]{12,13}$")

app = FastAPI(
    title="API Mock de Firma Electrónica (SAT)",
    description="Microservicio independiente para simular el sellado digital de documentos (puerto 8002).",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class FirmaSATRequest(BaseModel):
    rfc: str
    cadena_original: str
    entidad: str
    id_referencia: int


class FirmaSATResponse(BaseModel):
    valido: bool
    rfc: str
    numero_serie: str
    sello_digital: str
    fecha_sellado: str


@app.get("/health", tags=["Healthcheck"])
def health_check() -> dict[str, str]:
    return {"estatus": "ok", "servicio": "sat_mock_api"}


@app.post("/api/sat/firmar", response_model=FirmaSATResponse, tags=["Firma Electrónica"])
def firmar_documento(payload: FirmaSATRequest) -> FirmaSATResponse:
    rfc_norm = payload.rfc.strip().upper()
    if not RFC_PATTERN.fullmatch(rfc_norm):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="RFC inválido: debe contener entre 12 y 13 caracteres alfanuméricos.",
        )

    fecha_sellado = datetime.now(timezone.utc).isoformat()
    nonce = secrets.token_hex(8)
    material = f"{rfc_norm}|{payload.cadena_original}|{payload.entidad}|{payload.id_referencia}|{fecha_sellado}|{nonce}"
    sello_digital = hashlib.sha256(material.encode("utf-8")).hexdigest()
    numero_serie = f"000010000005{secrets.token_hex(4).upper()}"

    return FirmaSATResponse(
        valido=True,
        rfc=rfc_norm,
        numero_serie=numero_serie,
        sello_digital=sello_digital,
        fecha_sellado=fecha_sellado,
    )
