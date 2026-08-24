from datetime import date
from pydantic import BaseModel

class tipodehurto(BaseModel):
    nombre: str

class hurto(BaseModel):
    id_tipo_hurto: int
    denunciante: str
    direccion: str
    fecha_hurto: date

class UsuarioRegistro(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
