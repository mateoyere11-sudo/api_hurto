from fastapi import FastAPI, HTTPException
from database import crear_tabla, get_connection
from models import tipodehurto, hurto

app = FastAPI()

crear_tabla()

@app.get("/")
def inicio():
    return {"mensaje": "API funcionando correctamente"}


@app.post("/tipos_hurto")
def crear_tipo_hurto(tipo: tipodehurto):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO tipos_hurto (nombre) VALUES (%s)", (tipo.nombre,))
    conn.commit()
    cur.close()
    conn.close()
    return {"mensaje": "Tipo de hurto creado correctamente"}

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
def crear_hurto(hurto_data: hurto):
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
    return {"mensaje": "Hurto creado correctamente"}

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
