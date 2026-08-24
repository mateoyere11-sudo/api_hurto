from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from database import crear_tabla, get_connection
from models import tipodehurto, hurto, UsuarioRegistro, Token
from auth import hashear_password, verificar_password, crear_token, verificar_token
from auth import obtener_usuario_actual
import psycopg

app = FastAPI()

crear_tabla()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

@app.get("/")
def inicio():
    return {"mensaje": "API funcionando correctamente"}


@app.post("/tipos_hurto")
def crear_tipo_hurto(tipo: tipodehurto, usuario_actual:dict = Depends(obtener_usuario_actual)):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO tipos_hurto (nombre) VALUES (%s)", (tipo.nombre,))
    conn.commit()
    cur.close()
    conn.close()
    return {"mensaje": "Tipo de hurto creado correctamente", "Creado_por": usuario_actual["sub"]}

@app.get("/tipos_hurto")
def obtener_tipos_hurto():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tipos_hurto")
    tipos = cur.fetchall()
    cur.close()
    conn.close()
    return {"tipos": tipos}

@app.put("/tipo_hurto/{id}")
def actualizar_tipo_hurto(id: int, tipo: tipodehurto):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE tipos_hurto SET nombre = %s WHERE id = %s", (tipo.nombre, id))
    conn.commit()
    cur.close()
    conn.close()
    return {"mensaje": "Tipo de hurto actualizado correctamente"}

@app.delete("/tipo_hurto/{id}")
def eliminar_tipo_hurto(id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tipos_hurto WHERE id = %s", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"mensaje": "Tipo de hurto eliminado correctamente"}

@app.post("/hurtos")
def crear_hurto(hurto_data: hurto, usuario_actual:dict = Depends(obtener_usuario_actual)):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM tipos_hurto WHERE id = %s", (hurto_data.id_tipo_hurto,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="El tipo de hurto no existe")
    
    cur.execute("INSERT INTO hurtos (id_tipo_hurto, denunciante, direccion, fecha_hurto) VALUES (%s, %s, %s, %s)", 
                (hurto_data.id_tipo_hurto, hurto_data.denunciante, hurto_data.direccion, hurto_data.fecha_hurto))
    conn.commit()
    cur.close()
    conn.close()
    return {"mensaje": "Hurto creado correctamente",  "Creado_por": usuario_actual["sub"]}

@app.get("/hurtos")
def obtener_hurtos():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM hurtos")
    hurtos = cur.fetchall()
    cur.close()
    conn.close()

    return {"hurtos": hurtos}

@app.put("/hurtos/{id}")
def actualizar_hurto(id: int, hurto: hurto):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM tipos_hurto WHERE id = %s", (hurto.id_tipo_hurto,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="El tipo de hurto no existe")

    cur.execute("UPDATE hurtos SET id_tipo_hurto = %s, denunciante = %s, direccion = %s, fecha_hurto = %s WHERE id = %s", 
                (hurto.id_tipo_hurto, hurto.denunciante, hurto.direccion, hurto.fecha_hurto, id))
    conn.commit()
    cur.close()
    conn.close()

    return {"mensaje": "Hurto actualizado correctamente"}

@app.delete("/hurtos/{id}")
def eliminar_hurto(id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM hurtos WHERE id=%s", (id,))
    columnas = cur.rowcount
    conn.commit()
    conn.close()
    cur.close()

    if columnas == 0:
         raise HTTPException(status_code=404, detail="Registro de Hurto no encontrado")
    return {"message": "Hurto eliminado con exito"}

@app.post("/registro")
def registrar_usuario(usuario: UsuarioRegistro, usuario_actual:dict = Depends(obtener_usuario_actual)):
    conn = get_connection()
    cur = conn.cursor() 

    password_hash = hashear_password(usuario.password)

    try:
        cur.execute(
            "INSERT INTO usuarios (username, password_hash) VALUES (%s, %s) RETURNING id",
            (usuario.username, password_hash)
        )
        nuevo_id = cur.fetchone() ["id"]
        conn.commit()
    except psycopg.errors.UniqueViolation:
        conn.rollback()
        cur.close()
        conn.close()
        raise HTTPException(status_code=400, detail="Ese nombre de usuario ya existe")
    cur.close()
    conn.close()
    return {"mensaje": "Usuario registrado", "id": nuevo_id, "Creado_por": usuario_actual["sub"]}

{
  "username": "diego",
  "password": "clave123"
}

@app.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, username, password_hash FROM usuarios WHERE username = %s",
        (form_data.username,)
    )
    usuario = cur.fetchone()
    cur.close()
    conn.close()

    if not usuario or not verificar_password(form_data.password, usuario["password_hash"]):
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")

    token = crear_token({"sub": usuario["username"], "id": usuario["id"]})
    return {"access_token": token, "token_type": "bearer"}
