from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import Base, engine, get_db
import models
import schemas
from security import hashear_password, verificar_password, crear_access_token, verificar_access_token
from sqlalchemy import func

Base.metadata.create_all(bind=engine)

app = FastAPI()

security_scheme = HTTPBearer()

@app.get("/")
def inicio():
    return {"Mensaje": "Hola, mi backend funciona"}

@app.post("/registro", response_model=schemas.UsuarioRespuesta, status_code=status.HTTP_201_CREATED)
def registrar_usuario(usuario: schemas.UsuarioCrear, db: Session = Depends(get_db)):
    usuario_existente = db.query(models.Usuario).filter(models.Usuario.email == usuario.email).first()
    if usuario_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado"
        )
    
    password_hasheado = hashear_password(usuario.password)

    nuevo_usuario = models.Usuario(
        nombre=usuario.nombre,
        email=usuario.email,
        hashed_password=password_hasheado
    )

    db.add(nuevo_usuario)
    db.commit()
    db.refresh(nuevo_usuario)

    return nuevo_usuario

@app.post("/login", response_model=schemas.Token)
def login(credenciales: schemas.UsuarioLogin, db: Session = Depends(get_db)):
    usuario = db.query(models.Usuario).filter(models.Usuario.email == credenciales.email).first()


    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos"
        )
    
    if not verificar_password(credenciales.password, usuario.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos"
        )

    access_token = crear_access_token(data={"sub": str(usuario.id)})

    return {"access_token": access_token, "token_type": "bearer"}

def obtener_usuario_actual(
    credenciales: HTTPAuthorizationCredentials = Depends(security_scheme),
    db: Session = Depends(get_db)
):
    token = credenciales.credentials
    usuario_id = verificar_access_token(token)

    if usuario_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado"
        )

    usuario = db.query(models.Usuario).filter(models.Usuario.id == int(usuario_id)).first()

    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado"
        )

    return usuario

def calcular_estado_presupuesto(presupuesto: models.Presupuesto, db: Session):
    mes_transaccion = func.to_char(models.Transaccion.fecha, "YYYY-MM")
    mes_actual = func.to_char(func.now(), "YYYY-MM")

    gastado = db.query(func.sum(models.Transaccion.monto)).filter(
        models.Transaccion.usuario_id == presupuesto.usuario_id,
        models.Transaccion.categoria == presupuesto.categoria,
        models.Transaccion.tipo == "gasto",
        mes_transaccion == mes_actual
    ).scalar()

    if gastado is None:
        gastado = 0.0

    if presupuesto.limite > 0:
        porcentaje = round(gastado / presupuesto.limite * 100)
    else:
        porcentaje = 0

    if porcentaje >= 100:
        estado = "excedido"
    elif porcentaje >= 80:
        estado = "cerca"
    else:
        estado = "ok"

    return {
        "id": presupuesto.id,
        "categoria": presupuesto.categoria,
        "limite": presupuesto.limite,
        "usuario_id": presupuesto.usuario_id,
        "gastado": gastado,
        "porcentaje": porcentaje,
        "estado": estado
    }

def calcular_estado_meta(meta: models.Meta):
    if meta.meses > 0:
        cuota_mensual = meta.objetivo / meta.meses
    else:
        cuota_mensual = 0.0

    if meta.objetivo > 0:
        porcentaje = round(meta.ahorrado / meta.objetivo * 100)
    else:
        porcentaje = 0

    falta = meta.objetivo - meta.ahorrado

    if falta < 0:
        falta = 0.0

    return {
        "id": meta.id,
        "nombre": meta.nombre,
        "objetivo": meta.objetivo,
        "meses": meta.meses,
        "ahorrado": meta.ahorrado,
        "usuario_id": meta.usuario_id,
        "cuota_mensual": cuota_mensual,
        "porcentaje": porcentaje,
        "falta": falta
    }


@app.get("/perfil", response_model=schemas.UsuarioRespuesta)
def perfil(usuario_actual: models.Usuario = Depends(obtener_usuario_actual)):
    return usuario_actual

@app.post("/transacciones", response_model=schemas.TransaccionRespuesta, status_code=status.HTTP_201_CREATED)
def crear_transaccion(
    transaccion: schemas.TransaccionCrear,
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    nueva_transaccion = models.Transaccion(
        monto= transaccion.monto,
        tipo=transaccion.tipo,
        categoria=transaccion.categoria,
        descripcion=transaccion.descripcion,
        usuario_id=usuario_actual.id
    )

    db.add(nueva_transaccion)
    db.commit()
    db.refresh(nueva_transaccion)

    return nueva_transaccion


@app.get("/transacciones", response_model=list[schemas.TransaccionRespuesta])
def listar_transacciones(
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    transacciones = db.query(models.Transaccion).filter(
        models.Transaccion.usuario_id == usuario_actual.id
    ).all()

    return transacciones


@app.put("/transacciones/{transaccion_id}", response_model=schemas.TransaccionRespuesta)
def actualizar_transaccion(
    transaccion_id: int,
    transaccion: schemas.TransaccionCrear,
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    transaccion_db = db.query(models.Transaccion).filter(
        models.Transaccion.id == transaccion_id,
        models.Transaccion.usuario_id == usuario_actual.id
    ).first()

    if transaccion_db is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transacción no encontrada"
        )

    transaccion_db.monto = transaccion.monto
    transaccion_db.tipo = transaccion.tipo
    transaccion_db.categoria = transaccion.categoria
    transaccion_db.descripcion = transaccion.descripcion

    db.commit()
    db.refresh(transaccion_db)

    return transaccion_db


@app.delete("/transacciones/{transaccion_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_transaccion(
    transaccion_id: int,
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    transaccion_db = db.query(models.Transaccion).filter(
        models.Transaccion.id == transaccion_id,
        models.Transaccion.usuario_id == usuario_actual.id
    ).first()

    if transaccion_db is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transacción no encontrada"
        )

    db.delete(transaccion_db)
    db.commit()

    return None

@app.post("/presupuestos", response_model=schemas.PresupuestoRespuesta, status_code=status.HTTP_201_CREATED)
def crear_presupuesto(
    presupuesto: schemas.PresupuestoCrear,
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    nuevo_presupuesto = models.Presupuesto(
        categoria=presupuesto.categoria,
        limite=presupuesto.limite,
        usuario_id=usuario_actual.id
    )

    db.add(nuevo_presupuesto)
    db.commit()
    db.refresh(nuevo_presupuesto)

    return calcular_estado_presupuesto(nuevo_presupuesto, db)

@app.get("/presupuestos", response_model=list[schemas.PresupuestoRespuesta])
def listar_presupuestos(
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    presupuestos = db.query(models.Presupuesto).filter(
        models.Presupuesto.usuario_id == usuario_actual.id
    ).all()

    return [calcular_estado_presupuesto(p, db) for p in presupuestos]

@app.put("/presupuestos/{presupuesto_id}", response_model=schemas.PresupuestoRespuesta)
def actualizar_presupuesto(
    presupuesto_id: int,
    presupuesto: schemas.PresupuestoCrear,
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    presupuesto_db = db.query(models.Presupuesto).filter(
        models.Presupuesto.id == presupuesto_id,
        models.Presupuesto.usuario_id == usuario_actual.id
    ).first()

    if presupuesto_db is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Presupuesto no encontrado"
        )

    presupuesto_db.categoria = presupuesto.categoria
    presupuesto_db.limite = presupuesto.limite

    db.commit()
    db.refresh(presupuesto_db)

    return calcular_estado_presupuesto(presupuesto_db, db)

@app.delete("/presupuestos/{presupuesto_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_presupuesto(
    presupuesto_id: int,
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    presupuesto_db = db.query(models.Presupuesto).filter(
        models.Presupuesto.id == presupuesto_id,
        models.Presupuesto.usuario_id == usuario_actual.id
    ).first()

    if presupuesto_db is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Presupuesto no encontrado"
        )

    db.delete(presupuesto_db)
    db.commit()

    return None

@app.post("/metas", response_model=schemas.MetaRespuesta, status_code=status.HTTP_201_CREATED)
def crear_meta(
    meta: schemas.MetaCrear,
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    nueva_meta = models.Meta(
        nombre=meta.nombre,
        objetivo=meta.objetivo,
        meses=meta.meses,
        usuario_id=usuario_actual.id
    )

    db.add(nueva_meta)
    db.commit()
    db.refresh(nueva_meta)

    return calcular_estado_meta(nueva_meta)


@app.get("/metas", response_model=list[schemas.MetaRespuesta])
def listar_metas(
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    metas = db.query(models.Meta).filter(
        models.Meta.usuario_id == usuario_actual.id
    ).all()

    return [calcular_estado_meta(m) for m in metas]

@app.post("/metas/{meta_id}/aportar", response_model=schemas.MetaRespuesta)
def aportar_a_meta(
    meta_id: int,
    aporte: schemas.MetaAporte,
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    meta_db = db.query(models.Meta).filter(
        models.Meta.id == meta_id,
        models.Meta.usuario_id == usuario_actual.id
    ).first()

    if meta_db is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meta no encontrada"
        )

    if aporte.monto <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El monto del aporte debe ser mayor a cero"
        )

    meta_db.ahorrado = meta_db.ahorrado + aporte.monto

    if meta_db.ahorrado > meta_db.objetivo:
        meta_db.ahorrado = meta_db.objetivo

    db.commit()
    db.refresh(meta_db)

    return calcular_estado_meta(meta_db)

@app.post("/metas/calcular-fondo-emergencia", response_model=schemas.FondoEmergenciaRespuesta)
def calcular_fondo_emergencia(
    datos: schemas.FondoEmergenciaCalculo,
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    if datos.gastos_mensuales <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Los gastos mensuales deben ser mayores a cero"
        )

    if datos.meses_colchon <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Los meses de colchón deben ser mayores a cero"
        )

    if datos.plazo_meses <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El plazo debe ser mayor a cero"
        )

    objetivo = datos.gastos_mensuales * datos.meses_colchon
    cuota_mensual = objetivo / datos.plazo_meses

    return {
        "gastos_mensuales": datos.gastos_mensuales,
        "meses_colchon": datos.meses_colchon,
        "plazo_meses": datos.plazo_meses,
        "objetivo": objetivo,
        "cuota_mensual": cuota_mensual
    }

@app.put("/metas/{meta_id}", response_model=schemas.MetaRespuesta)
def actualizar_meta(
    meta_id: int,
    meta: schemas.MetaCrear,
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    meta_db = db.query(models.Meta).filter(
        models.Meta.id == meta_id,
        models.Meta.usuario_id == usuario_actual.id
    ).first()

    if meta_db is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meta no encontrada"
        )

    meta_db.nombre = meta.nombre
    meta_db.objetivo = meta.objetivo
    meta_db.meses = meta.meses

    db.commit()
    db.refresh(meta_db)

    return calcular_estado_meta(meta_db)

@app.delete("/metas/{meta_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_meta(
    meta_id: int,
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    meta_db = db.query(models.Meta).filter(
        models.Meta.id == meta_id,
        models.Meta.usuario_id == usuario_actual.id
    ).first()

    if meta_db is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meta no encontrada"
        )

    db.delete(meta_db)
    db.commit()

    return None

@app.get("/analisis/resumen", response_model=schemas.ResumenDashboard)
def resumen_dashboard(
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    ingresos = db.query(func.sum(models.Transaccion.monto)).filter(
        models.Transaccion.usuario_id == usuario_actual.id,
        models.Transaccion.tipo == "ingreso"
    ).scalar()

    gastos = db.query(func.sum(models.Transaccion.monto)).filter(
        models.Transaccion.usuario_id == usuario_actual.id,
        models.Transaccion.tipo == "gasto"
    ).scalar()

    if ingresos is None:
        ingresos = 0.0

    if gastos is None:
        gastos = 0.0

    saldo = ingresos - gastos

    return {
        "ingresos": ingresos,
        "gastos": gastos,
        "saldo": saldo
    }

@app.get("/analisis/por-categoria", response_model=list[schemas.GastoPorCategoria])
def gasto_por_categoria(
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    resultados = db.query(
        models.Transaccion.categoria,
        func.sum(models.Transaccion.monto)
    ).filter(
        models.Transaccion.usuario_id == usuario_actual.id,
        models.Transaccion.tipo == "gasto"
    ).group_by(models.Transaccion.categoria).all()

    total_gastos = sum(total for categoria, total in resultados)

    lista = []
    for categoria, total in resultados:
        if total_gastos > 0:
            porcentaje = round(total / total_gastos * 100)
        else:
            porcentaje = 0
        lista.append({
            "categoria": categoria,
            "total": total,
            "porcentaje": porcentaje
        })

    lista.sort(key=lambda x: x["total"], reverse=True)

    return lista

@app.get("/analisis/por-mes", response_model=list[schemas.GastoPorMes])
def gasto_por_mes(
    db: Session = Depends(get_db),
    usuario_actual: models.Usuario = Depends(obtener_usuario_actual)
):
    mes = func.to_char(models.Transaccion.fecha, "YYYY-MM")

    resultados = db.query(
        mes,
        func.sum(models.Transaccion.monto)
    ).filter(
        models.Transaccion.usuario_id == usuario_actual.id,
        models.Transaccion.tipo == "gasto"
    ).group_by(mes).order_by(mes).all()

    lista = []
    for mes_valor, total in resultados:
        lista.append({
            "mes": mes_valor,
            "total": total
        })

    return lista