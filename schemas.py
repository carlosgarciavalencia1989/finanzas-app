from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime

class UsuarioCrear(BaseModel):
    nombre: str
    email: EmailStr
    password: str

class UsuarioRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    email: EmailStr

class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str

class TransaccionCrear(BaseModel):
    monto: float
    tipo: str
    categoria: str
    descripcion: str | None = None

class TransaccionRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    monto: float
    tipo: str
    categoria: str
    descripcion: str | None
    fecha: datetime
    usuario_id: int

class PresupuestoCrear(BaseModel):
    categoria: str
    limite: float

class PresupuestoRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    categoria: str
    limite: float
    usuario_id: int

    gastado: float
    porcentaje: int
    estado: str

class MetaCrear(BaseModel):
    nombre: str
    objetivo: float
    meses: int


class MetaRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    objetivo: float
    meses: int
    ahorrado: float
    usuario_id: int

    cuota_mensual: float
    porcentaje: int
    falta: float


class MetaAporte(BaseModel):
    monto: float

class FondoEmergenciaCalculo(BaseModel):
    gastos_mensuales: float
    meses_colchon: int
    plazo_meses: int


class FondoEmergenciaRespuesta(BaseModel):
    gastos_mensuales: float
    meses_colchon: int
    plazo_meses: int
    objetivo: float
    cuota_mensual: float

class ResumenDashboard(BaseModel):
    ingresos: float
    gastos: float
    saldo: float

class GastoPorCategoria(BaseModel):
    categoria: str
    total: float
    porcentaje: int

class GastoPorMes(BaseModel):
    mes: str
    total: float