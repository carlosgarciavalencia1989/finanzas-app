# 📘 Documentación del Proyecto — Finanzas App

> **Documento vivo.** Se actualiza al final de cada sesión. Registra la arquitectura, la explicación de cada archivo línea por línea, los conceptos aprendidos y el estado del proyecto.
>
> **Autor:** Carlos · **Última actualización:** Sesión 22 (dashboard, agregar transacciones, Presupuestos y Metas en la app)

---

## 📑 Índice

1. [Visión general del proyecto](#1-visión-general-del-proyecto)
2. [Arquitectura general](#2-arquitectura-general)
3. [Estructura de archivos](#3-estructura-de-archivos)
4. [Configuración del entorno](#4-configuración-del-entorno)
5. [Trabajar en dos equipos](#5-trabajar-en-dos-equipos)
6. [Explicación de cada archivo (línea por línea)](#6-explicación-de-cada-archivo-línea-por-línea)
7. [Conceptos clave aprendidos](#7-conceptos-clave-aprendidos)
8. [Comandos de referencia rápida](#8-comandos-de-referencia-rápida)
9. [Estado actual y próximos pasos](#9-estado-actual-y-próximos-pasos)
10. [Registro de sesiones](#10-registro-de-sesiones)
11. [App móvil (Expo)](#11-app-móvil-expo)
- [Anexo A — Instalación de herramientas desde cero](#anexo-a--instalación-de-herramientas-desde-cero)

---

## 1. Visión general del proyecto

**Finanzas App** es una aplicación de finanzas personales en pesos colombianos (COP). Permite registrar ingresos y gastos, ver un dashboard con el saldo, gestionar presupuestos por categoría con alertas automáticas, analizar el gasto y crear metas de ahorro (incluida una calculadora de fondo de emergencia).

Este proyecto es, sobre todo, un **vehículo de aprendizaje**: el objetivo es entender cada pieza que se construye, no solo hacerla funcionar.

**Stack técnico:**

| Capa | Tecnología |
|------|------------|
| Backend | FastAPI (Python) |
| Base de datos | PostgreSQL |
| ORM | SQLAlchemy |
| Servidor | Uvicorn |
| Seguridad | pwdlib (Argon2) + PyJWT |
| App móvil | React Native con Expo SDK 54 (TypeScript) |
| Control de versiones | Git + GitHub |

**Repositorios** (cuenta `carlosgarciavalencia1989`):
- `finanzas-app` → el backend y este documento.
- `finanzas-app-movil` → la app del celular (ver sección 11).

---

## 2. Arquitectura general

La app tiene tres capas. La mejor analogía es un **restaurante**:

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│   FRONTEND  │ ───▶ │   BACKEND   │ ───▶ │ BASE DE DATOS│
│  (comedor)  │      │  (cocina)   │      │  (despensa) │
│             │ ◀─── │             │ ◀─── │             │
└─────────────┘      └─────────────┘      └─────────────┘
   Lo que ve          FastAPI: recibe        PostgreSQL:
   el usuario         peticiones, aplica     guarda los datos
                      la lógica              de forma permanente
```

- **Frontend (comedor):** la pantalla con la que interactúa el usuario.
- **Backend (cocina):** donde vive la lógica. Recibe peticiones, las procesa y responde. Es lo que estamos construyendo con FastAPI.
- **Base de datos (despensa):** donde se guardan los datos de forma permanente. Es PostgreSQL.
- **La API (el mesero):** es la que comunica al frontend con el backend, llevando pedidos y trayendo respuestas.

**Flujo de una petición típica** (ejemplo: registrarse):

1. El usuario envía sus datos (nombre, email, password) desde el frontend.
2. FastAPI recibe la petición en el endpoint `/registro`.
3. Pydantic **valida** los datos automáticamente.
4. La lógica del endpoint hashea la contraseña y prepara el usuario.
5. SQLAlchemy **traduce** la orden y la guarda en PostgreSQL.
6. FastAPI responde con los datos seguros (sin la contraseña).

---

## 3. Estructura de archivos

```
finanzas-app/
├── venv/                 # Entorno virtual (NO se sube a GitHub)
├── .env                  # Secretos: contraseñas, clave JWT (NO se sube)
├── .gitignore            # Lista de lo que Git debe ignorar
├── requirements.txt      # Lista de librerías del proyecto
├── README.md             # Descripción del proyecto
├── DOCUMENTACION.md      # Este documento
├── database.py           # Conexión a PostgreSQL + sesión + get_db
├── models.py             # Definición de tablas (clases SQLAlchemy)
├── schemas.py            # Formas de datos que entran/salen (Pydantic)
├── security.py           # Hasheo de contraseñas + creación de tokens JWT
└── main.py               # App FastAPI + todos los endpoints
```

**Regla mental de qué va en cada archivo:**

- `database.py` → **plomería**: cómo conectarse a la base de datos.
- `models.py` → **cómo se guardan** los datos (estructura de las tablas).
- `schemas.py` → **cómo viajan** los datos por la API (entrada/salida).
- `security.py` → todo lo relacionado con **contraseñas y tokens**.
- `main.py` → los **endpoints** (las rutas de la API) y el arranque de la app.

**Lo que NUNCA se sube a GitHub** (está en `.gitignore`):
- `venv/` — se recrea en cada equipo.
- `.env` — contiene secretos; se recrea a mano en cada equipo.
- `__pycache__/`, `*.pyc` — archivos temporales de Python.

---

## 4. Configuración del entorno

Pasos para dejar un equipo listo para desarrollar (resumen de las primeras sesiones).

### Herramientas base a instalar (resumen)
- **Python** (verificar con `python --version`)
- **Node.js** (verificar con `node --version`) — para el frontend futuro
- **Git** (verificar con `git --version`)
- **VS Code** (editor de código)
- **PostgreSQL + pgAdmin** (motor de base de datos + su interfaz visual)

> El paso a paso completo de instalación de cada una está en el **Anexo A** al final de este documento.

### Configurar Git (una vez por equipo)
```powershell
git config --global user.name "Tu Nombre"
git config --global user.email "tucorreo@ejemplo.com"
```

### Arreglar PowerShell (si npm o activar el venv falla)
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Entorno virtual (venv)
El `venv` es una "caja" aislada donde viven las librerías del proyecto, separada del Python global del sistema.
```powershell
python -m venv venv            # crear la caja
.\venv\Scripts\Activate.ps1    # activarla (aparece (venv) al inicio de la línea)
```
> **Fuente de verdad:** si ves `(venv)` al inicio de la línea de la terminal, el entorno está activo. Ignora avisos de VS Code que sugieran crear otro entorno.

### Instalar librerías
Desde cero (equipo nuevo):
```powershell
pip install -r requirements.txt
```
O individualmente (como se hizo la primera vez):
```powershell
pip install fastapi uvicorn
pip install sqlalchemy psycopg2-binary
pip install "pwdlib[argon2]"
pip install "pydantic[email]"
pip install python-dotenv
pip install pyjwt
```

### Arrancar el servidor
```powershell
uvicorn main:app --reload
```
- `main` = archivo `main.py` · `app` = la variable `app = FastAPI()`
- `--reload` = reinicia solo al guardar cambios (para desarrollo)
- Corre en `http://127.0.0.1:8000`
- **Para que el celular lo alcance**, agrega `--host 0.0.0.0`: `uvicorn main:app --reload --host 0.0.0.0`
- Documentación interactiva en `http://127.0.0.1:8000/docs`

> ⚠️ El servidor debe quedarse corriendo en su terminal. Si la cierras o presionas `Ctrl+C`, se apaga y el navegador dará `ERR_CONNECTION_REFUSED`. Usa una **segunda terminal** para otros comandos.

---

## 5. Trabajar en dos equipos

El proyecto vive en dos máquinas (portátil y PC de mesa), sincronizadas por GitHub.

> Son **dos repositorios**: `finanzas-app` (backend) y `finanzas-app-movil` (app). El `git pull` y el `git push` se hacen **en cada uno**.

**Qué viaja y qué no:**

| Elemento | ¿Viaja por GitHub? | Cómo se obtiene en el otro equipo |
|----------|--------------------|-----------------------------------|
| Código (`.py`) | ✅ Sí | `git clone` / `git pull` |
| `requirements.txt` | ✅ Sí | Viene con el clon |
| `venv/` | ❌ No | Se recrea: `python -m venv venv` |
| `.env` | ❌ No | Se crea a mano con los secretos locales |
| Base de datos `finanzas` | ❌ No | Se crea en el PostgreSQL local |
| Los datos guardados | ❌ No | Cada equipo tiene sus propios datos |

**Disciplina de oro para no desincronizarse:**

> 🔽 **Bajo antes de empezar:** `git pull`
> 🔼 **Subo antes de irme:** `git add .` → `git commit -m "..."` → `git push`

**Configurar un equipo nuevo (resumen):**
1. `git clone https://github.com/carlosgarciavalencia1989/finanzas-app.git`
2. Recrear el venv: `python -m venv venv` + activarlo
3. Instalar librerías: `pip install -r requirements.txt`
4. Crear el `.env` con la contraseña de PostgreSQL **de ese equipo**
5. Crear la base de datos `finanzas` en pgAdmin
6. Arrancar: `uvicorn main:app --reload` (la tabla `usuarios` se crea sola)

> ⚠️ **Un venv no se mueve ni se copia.** Guarda por dentro la ruta completa donde se creó. Si cambias la carpeta del proyecto de lugar, sale `Fatal error in launcher: Unable to create process`. Solución: borrar la carpeta `venv` y crearla de nuevo.

> ⚠️ **Si `python` no se reconoce** pero está instalado, usa su ruta completa para crear el venv:
> ```powershell
> $py = "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe"
> & $py -m venv venv
> ```
> Con el venv activo, `python` ya funciona.

**Generar/actualizar `requirements.txt`** (cuando instalas una librería nueva):
```powershell
pip freeze > requirements.txt
```

---

## 6. Explicación de cada archivo (línea por línea)

### 📄 `database.py` — La conexión a la base de datos

```python
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

URL_BASE_DATOS = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(URL_BASE_DATOS)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

- **`import os`** → módulo de Python para hablar con el sistema operativo, incluyendo leer variables de entorno. Viene incluido.
- **`from dotenv import load_dotenv`** → trae la función que carga el archivo `.env`.
- **`from sqlalchemy import create_engine`** → la herramienta que crea el "motor" de conexión.
- **`from sqlalchemy.orm import sessionmaker, declarative_base`** → `sessionmaker` fabrica sesiones; `declarative_base` es la base de la que heredan las tablas. Vienen del submódulo `.orm`.
- **`load_dotenv()`** → lee el `.env` y pone sus variables a disposición del programa. Debe correr **antes** de leerlas.
- **`os.getenv("DB_USER")`** (y las siguientes) → recuperan cada dato del `.env`. Así los secretos viven en el `.env` y el código solo los referencia por nombre.
- **`URL_BASE_DATOS = f"postgresql://..."`** → la dirección completa a la base de datos. La `f` la convierte en un **f-string** (cadena formateada) que inserta las variables entre `{llaves}`. Formato: `postgresql://usuario:contraseña@host:puerto/nombre_bd`.
- **`engine = create_engine(URL_BASE_DATOS)`** → crea el **motor**: el objeto central que gestiona la comunicación con PostgreSQL.
- **`SessionLocal = sessionmaker(...)`** → una **fábrica** que produce sesiones (conversaciones temporales con la BD).
  - `bind=engine` → ata la fábrica al motor.
  - `autocommit=False` / `autoflush=False` → los cambios no se guardan automáticamente; tú los confirmas con `commit`. Control total.
- **`Base = declarative_base()`** → la clase "molde madre" de la que heredarán todas las tablas.
- **`get_db()`** → **dependencia** que da una sesión a cada endpoint y la cierra al terminar.
  - `db = SessionLocal()` → produce una sesión nueva.
  - `try / finally` → garantiza que el cierre ocurra pase lo que pase.
  - `yield db` → "presta" la sesión al endpoint y vuelve aquí al terminar.
  - `db.close()` → cierra la sesión, liberando la conexión.

---

### 📄 `models.py` — La tabla de usuarios

```python
from sqlalchemy import Column, Integer, String
from database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
```

- **`from sqlalchemy import Column, Integer, String`** → `Column` define una columna; `Integer` y `String` son tipos de dato (número entero y texto).
- **`from database import Base`** → trae la "molde madre" para que la tabla herede de ella. (Ejemplo de cómo los archivos se conectan entre sí.)
- **`class Usuario(Base):`** → una clase que hereda de `Base` = una tabla. Nombre en singular y mayúscula por convención.
- **`__tablename__ = "usuarios"`** → el nombre **real** de la tabla en PostgreSQL (plural, minúscula). Hace el puente entre el nombre de la clase y el de la tabla.
- **Columnas** — opciones dentro de `Column(...)`:
  - `primary_key=True` → llave primaria: el identificador único de cada fila (PostgreSQL lo autonumera 1, 2, 3…).
  - `index=True` → crea un índice para búsquedas rápidas (útil en `id` y `email`).
  - `nullable=False` → la columna no puede quedar vacía.
  - `unique=True` → el valor no se puede repetir (dos usuarios no pueden tener el mismo email).
  - `hashed_password` → guarda la contraseña **hasheada**, nunca en texto plano. El nombre lo recuerda.

**Modelo `Transaccion` (agregado en Sesión 10):** la tabla de ingresos y gastos, conectada a `usuarios`.

```python
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class Usuario(Base):
    __tablename__ = "usuarios"
    # ... columnas de arriba ...
    transacciones = relationship("Transaccion", back_populates="usuario")


class Transaccion(Base):
    __tablename__ = "transacciones"

    id = Column(Integer, primary_key=True, index=True)
    monto = Column(Float, nullable=False)
    tipo = Column(String, nullable=False)
    categoria = Column(String, nullable=False)
    descripcion = Column(String, nullable=True)
    fecha = Column(DateTime(timezone=True), server_default=func.now())

    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)

    usuario = relationship("Usuario", back_populates="transacciones")
```

- **`Float`** → tipo para números con decimales (el monto puede ser `45000.50`).
- **`DateTime`** → tipo para guardar fecha y hora.
- **`descripcion` con `nullable=True`** → único campo opcional (una transacción puede no tener descripción).
- **`fecha` con `server_default=func.now()`** → la base de datos pone la fecha/hora automáticamente al crear el registro.
- **`usuario_id = Column(Integer, ForeignKey("usuarios.id"))`** → **la llave foránea.** Guarda el `id` del usuario dueño y le dice a la BD que ese número es una referencia real a la tabla `usuarios`. Es lo que hace la app multiusuario.
- **`relationship(...)` + `back_populates`** → atajos de Python para navegar la conexión: `mi_usuario.transacciones` (todas las de un usuario) y `mi_transaccion.usuario` (el dueño de una transacción). No crean columnas nuevas; `back_populates` conecta las dos puntas.

> **ForeignKey vs. relationship:** la `ForeignKey` es la conexión física (columna real en la BD); `relationship` es solo comodidad de código para navegarla.

**Modelo `Presupuesto` (Sesión 12):** límites de gasto por categoría.

```python
class Presupuesto(Base):
    __tablename__ = "presupuestos"

    id = Column(Integer, primary_key=True, index=True)
    categoria = Column(String, nullable=False)
    limite = Column(Float, nullable=False)

    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)

    usuario = relationship("Usuario", back_populates="presupuestos")
```

- Guarda solo `categoria`, `limite` y el dueño. **No guarda** el gasto, el porcentaje ni el estado → esos se **calculan** al consultar, sumando transacciones.

**Modelo `Meta` (Sesión 14):** metas de ahorro.

```python
class Meta(Base):
    __tablename__ = "metas"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    objetivo = Column(Float, nullable=False)
    meses = Column(Integer, nullable=False)
    ahorrado = Column(Float, nullable=False, default=0.0)

    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)

    usuario = relationship("Usuario", back_populates="metas")
```

- **`meses` es `Integer`** → los meses son números enteros; `objetivo` y `ahorrado` son `Float` porque son dinero.
- **`default=0.0`** → una meta nueva arranca con cero ahorrado. Lo pone SQLAlchemy desde Python, a diferencia de `server_default`, que lo pone la base de datos.
- **No guarda** cuota, porcentaje ni lo que falta → se calculan.

En `Usuario` se agregaron las otras puntas de la relación:

```python
presupuestos = relationship("Presupuesto", back_populates="usuario")
metas = relationship("Meta", back_populates="usuario")
```

---

### 📄 `security.py` — Contraseñas y tokens

```python
import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from pwdlib import PasswordHash

load_dotenv()

password_hash = PasswordHash.recommended()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def hashear_password(password: str) -> str:
    return password_hash.hash(password)


def verificar_password(password_plano: str, password_hasheado: str) -> bool:
    return password_hash.verify(password_plano, password_hasheado)


def crear_access_token(data: dict) -> str:
    to_encode = data.copy()
    expira = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expira})
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token
```

**Importaciones:**
- **`from datetime import datetime, timedelta, timezone`** → manejo de fechas/horas para calcular cuándo expira el token. `datetime` = un momento, `timedelta` = una duración, `timezone` = zona horaria.
- **`import jwt`** → la librería PyJWT (se instala como `pyjwt` pero se importa como `jwt`).
- **`from pwdlib import PasswordHash`** → la herramienta de hasheo.

**Configuración:**
- **`password_hash = PasswordHash.recommended()`** → objeto de hasheo con los ajustes recomendados (usa Argon2 por debajo).
- **`SECRET_KEY = os.getenv("SECRET_KEY")`** → la clave secreta con la que se firman los tokens (vive en el `.env`).
- **`ALGORITHM = "HS256"`** → el algoritmo estándar de firma de JWT.
- **`ACCESS_TOKEN_EXPIRE_MINUTES = 30`** → cuánto dura un token antes de caducar (seguridad).

**Funciones:**
- **`hashear_password(password)`** → convierte una contraseña en texto plano en un hash irreversible (`$argon2id$...`). El `: str` y `-> str` son anotaciones de tipo (entra texto, sale texto).
- **`verificar_password(plano, hasheado)`** → compara la contraseña que el usuario escribe con el hash guardado. Devuelve `True`/`False`. Nunca ve la contraseña original.
- **`crear_access_token(data)`** → la "fábrica de manillas":
  - `to_encode = data.copy()` → copia el diccionario para no modificar el original.
  - `expira = datetime.now(timezone.utc) + timedelta(...)` → calcula el momento de expiración (ahora + 30 min).
  - `to_encode.update({"exp": expira})` → agrega la expiración. `exp` es un nombre estándar de JWT que la librería reconoce sola.
  - `jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)` → genera el token firmado (`xxxxx.yyyyy.zzzzz`). La firma con la clave secreta lo hace imposible de falsificar.

**Función `verificar_access_token` (agregada en Sesión 9):** la contraria de `crear_access_token` — lee un token y valida que sea auténtico.

```python
from jwt.exceptions import InvalidTokenError


def verificar_access_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        usuario_id = payload.get("sub")
        if usuario_id is None:
            return None
        return usuario_id
    except InvalidTokenError:
        return None
```

- **`InvalidTokenError`** → el error que lanza la librería si un token es inválido (firma alterada, expirado…). Lo importamos para atraparlo.
- **`jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])`** → el corazón: verifica la firma con tu clave, comprueba que no haya expirado, y si todo está bien devuelve el payload. Nota: al decodificar es `algorithms=[...]` (plural, en lista), al crear era `algorithm=` (singular).
- **`payload.get("sub")`** → saca el `id` del usuario del token. Usa `.get()` (no `["sub"]`) para devolver `None` en vez de reventar si falta.
- **`try / except`** → si el token es malo, devuelve `None` sin tumbar el servidor.
- **En resumen:** devuelve el `id` del usuario si el token es válido, o `None` si no. Es el "portero que revisa la manilla".

---

### 📄 `schemas.py` — Formas de datos de la API

```python
from pydantic import BaseModel, EmailStr, ConfigDict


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
```

**Concepto clave:** un "esquema" (Pydantic) describe la **forma de los datos que viajan por la API**, distinto del "modelo" (`models.py`) que describe **cómo se guardan** en la BD. Un mismo usuario tiene tres caras: lo que entra, lo que se guarda, y lo que sale.

- **`BaseModel`** → clase base de la que heredan los esquemas (da validación automática).
- **`EmailStr`** → tipo que valida que el texto sea un email con formato correcto.
- **`ConfigDict`** → herramienta para configurar el comportamiento de un esquema.

**`UsuarioCrear`** (lo que ENTRA al registrarse): `nombre`, `email`, `password` (en texto plano; el endpoint lo hashea).

**`UsuarioRespuesta`** (lo que SALE): `id`, `nombre`, `email`. **NO incluye la contraseña** (ni plana ni hasheada).
- `model_config = ConfigDict(from_attributes=True)` → permite a Pydantic leer datos directamente de un objeto SQLAlchemy (no solo de un diccionario). Es el puente objeto-tabla → respuesta-API.

**`UsuarioLogin`** (lo que ENTRA al iniciar sesión): solo `email` y `password` (no pide nombre).

**`Token`** (lo que SALE del login): `access_token` (el token) y `token_type` (`"bearer"`).

**Esquemas de transacciones (agregados en Sesión 10):**

```python
from datetime import datetime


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
```

- **`TransaccionCrear`** (lo que ENTRA): `monto`, `tipo`, `categoria`, `descripcion`. **NO incluye `usuario_id` ni `fecha`** → el `usuario_id` se saca del token (seguridad: nadie crea transacciones a nombre de otro), y la `fecha` la pone la BD sola.
- **`descripcion: str | None = None`** → campo opcional. El `| None` significa "texto **o** nada"; el `= None` es el valor por defecto si no se envía.
- **`TransaccionRespuesta`** (lo que SALE): incluye todo, incluidos `id`, `fecha` y `usuario_id`, porque son datos que el usuario debe ver.
- **Cuidado con las tildes:** el campo se llama `descripcion` **sin tilde** en los tres archivos (modelo, esquema, endpoint). Escribirlo con tilde causa errores. Regla: nombres internos sin tildes; el texto que ve el usuario sí puede llevarlas.

**Esquemas de presupuestos (Sesión 12):**

```python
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
```

- **`PresupuestoCrear`** → el usuario solo envía la categoría y el límite.
- **`gastado`, `porcentaje` y `estado`** → **campos calculados**: no existen en la tabla, los arma el endpoint al responder.

**Esquemas de metas (Sesiones 15-16):**

```python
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
```

- **`MetaCrear`** no pide `ahorrado` → arranca en 0.
- **`MetaRespuesta`** agrega los calculados: `cuota_mensual`, `porcentaje` y `falta`.
- **`MetaAporte`** → solo el monto que se suma a la meta.
- **`FondoEmergencia...`** → entrada y salida de la calculadora. No tienen tabla.

**Esquemas de análisis (Sesión 17):**

```python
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
```

- **No llevan `ConfigDict(from_attributes=True)`** → se devuelven diccionarios armados a mano, no objetos de la BD.

---

### 📄 `main.py` — La app y los endpoints

```python
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import Base, engine, get_db
import models
import schemas
from security import hashear_password, verificar_password, crear_access_token

Base.metadata.create_all(bind=engine)

app = FastAPI()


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
```

**Importaciones y arranque:**
- **`from fastapi import FastAPI, Depends, HTTPException, status`** → `Depends` conecta dependencias; `HTTPException` devuelve errores controlados; `status` da nombres legibles a los códigos HTTP.
- **`from sqlalchemy.orm import Session`** → el tipo de una sesión, para anotar el parámetro `db`.
- **`Base.metadata.create_all(bind=engine)`** → crea en PostgreSQL todas las tablas que `Base` conoce. Por eso hay que `import models` (para que `Base` "se entere" de la tabla `Usuario`). Si la tabla ya existe, no hace nada.
- **`app = FastAPI()`** → crea la aplicación.

**Endpoint `GET /`** → un "hola mundo" que devuelve un diccionario (FastAPI lo convierte a JSON).

**Endpoint `POST /registro`:**
- `@app.post` → POST porque *crea* datos.
- `response_model=schemas.UsuarioRespuesta` → garantiza que la respuesta nunca incluya la contraseña (filtrado automático).
- `status_code=status.HTTP_201_CREATED` → devuelve `201` ("Creado") si todo sale bien.
- `usuario: schemas.UsuarioCrear` → FastAPI valida la entrada contra el esquema.
- `db: Session = Depends(get_db)` → inyecta una sesión de BD vía la dependencia.
- Lógica: (1) busca si el email ya existe → si sí, error `400`; (2) hashea la contraseña; (3) crea el objeto `Usuario`; (4) `db.add` + `db.commit` + `db.refresh` (prepara, confirma, y recarga para traer el `id`); (5) devuelve el usuario.

**Endpoint `POST /login`:**
- `response_model=schemas.Token` → la respuesta tendrá la forma `access_token` + `token_type`.
- Lógica: (1) busca el usuario por email; (2) si no existe → `401`; (3) verifica la contraseña con `verificar_password` → si falla, `401`; (4) crea el token con el `id` del usuario dentro (`sub`); (5) devuelve el token.
- **Detalle de seguridad:** el mensaje de error es vago a propósito ("Email o contraseña incorrectos"), sin decir cuál falló, para no revelar qué emails están registrados.
- `str(usuario.id)` → el `id` se convierte a texto porque el estándar JWT espera que `sub` sea un string.

**El "portero" `obtener_usuario_actual` y el endpoint protegido `/perfil` (Sesión 9):**

```python
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security_scheme = HTTPBearer()


def obtener_usuario_actual(
    credenciales: HTTPAuthorizationCredentials = Depends(security_scheme),
    db: Session = Depends(get_db)
):
    token = credenciales.credentials
    usuario_id = verificar_access_token(token)
    if usuario_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido o expirado")
    usuario = db.query(models.Usuario).filter(models.Usuario.id == int(usuario_id)).first()
    if usuario is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario no encontrado")
    return usuario


@app.get("/perfil", response_model=schemas.UsuarioRespuesta)
def perfil(usuario_actual: models.Usuario = Depends(obtener_usuario_actual)):
    return usuario_actual
```

- **`HTTPBearer`** → extrae el token de la cabecera `Authorization: Bearer <token>` automáticamente. Se crea una vez como `security_scheme`.
- **`obtener_usuario_actual`** → **el "portero".** Es una dependencia que: (1) saca el token, (2) lo verifica con `verificar_access_token`, (3) busca al usuario en la BD, y (4) lo devuelve. Si algo falla, corta con `401`.
- **`int(usuario_id)`** → el `id` venía como texto en el token; se convierte a número para comparar con la columna `id`.
- **El endpoint `/perfil`** → al poner `Depends(obtener_usuario_actual)`, queda **protegido**: solo se ejecuta si el token es válido. Esa sola línea blinda cualquier endpoint. Se reutiliza en todos los endpoints protegidos.

**El módulo de transacciones — CRUD completo (Sesiones 10-11):**

Cuatro endpoints, todos protegidos con `Depends(obtener_usuario_actual)`:

```python
# CREAR (C)
@app.post("/transacciones", response_model=schemas.TransaccionRespuesta, status_code=status.HTTP_201_CREATED)
def crear_transaccion(transaccion: schemas.TransaccionCrear, db: Session = Depends(get_db),
                      usuario_actual: models.Usuario = Depends(obtener_usuario_actual)):
    nueva_transaccion = models.Transaccion(
        monto=transaccion.monto, tipo=transaccion.tipo, categoria=transaccion.categoria,
        descripcion=transaccion.descripcion, usuario_id=usuario_actual.id)
    db.add(nueva_transaccion); db.commit(); db.refresh(nueva_transaccion)
    return nueva_transaccion

# LISTAR (R)
@app.get("/transacciones", response_model=list[schemas.TransaccionRespuesta])
def listar_transacciones(db: Session = Depends(get_db),
                         usuario_actual: models.Usuario = Depends(obtener_usuario_actual)):
    return db.query(models.Transaccion).filter(
        models.Transaccion.usuario_id == usuario_actual.id).all()

# EDITAR (U)
@app.put("/transacciones/{transaccion_id}", response_model=schemas.TransaccionRespuesta)
def actualizar_transaccion(transaccion_id: int, transaccion: schemas.TransaccionCrear,
                           db: Session = Depends(get_db),
                           usuario_actual: models.Usuario = Depends(obtener_usuario_actual)):
    transaccion_db = db.query(models.Transaccion).filter(
        models.Transaccion.id == transaccion_id,
        models.Transaccion.usuario_id == usuario_actual.id).first()
    if transaccion_db is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transacción no encontrada")
    transaccion_db.monto = transaccion.monto
    transaccion_db.tipo = transaccion.tipo
    transaccion_db.categoria = transaccion.categoria
    transaccion_db.descripcion = transaccion.descripcion
    db.commit(); db.refresh(transaccion_db)
    return transaccion_db

# BORRAR (D)
@app.delete("/transacciones/{transaccion_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_transaccion(transaccion_id: int, db: Session = Depends(get_db),
                         usuario_actual: models.Usuario = Depends(obtener_usuario_actual)):
    transaccion_db = db.query(models.Transaccion).filter(
        models.Transaccion.id == transaccion_id,
        models.Transaccion.usuario_id == usuario_actual.id).first()
    if transaccion_db is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transacción no encontrada")
    db.delete(transaccion_db); db.commit()
    return None
```

Claves de cada uno:
- **Crear (POST):** el `usuario_id` se toma de `usuario_actual.id` (del token), **no** del cuerpo → seguridad. Usa `add` + `commit` + `refresh`.
- **Listar (GET):** `response_model=list[...]` porque devuelve **varias**. El `.filter(usuario_id == usuario_actual.id)` hace que cada quien vea **solo las suyas**. `.all()` trae todas.
- **Editar (PUT):** ruta con **parámetro** `{transaccion_id}` (capturado por el parámetro `transaccion_id: int`). **Doble filtro** (`id` + `usuario_id`) por seguridad. Reasigna campos y hace `commit` + `refresh` (sin `add`, porque ya existía). Si no la encuentra → `404`.
- **Borrar (DELETE):** mismo doble filtro. `db.delete(...)` + `commit`. Devuelve `204` (borrado sin contenido).

> **Patrón reutilizable:** cualquier endpoint protegido solo necesita `usuario_actual = Depends(obtener_usuario_actual)`. Y para "recursos que pertenecen a un usuario", el doble filtro (`id` del recurso + `usuario_id` del token) es la clave de seguridad. Este mismo molde servirá para presupuestos, metas y análisis.

**El módulo de presupuestos — CRUD con alertas (Sesiones 12-13):**

La pieza nueva es la función que calcula el estado de cada presupuesto:

```python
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
```

- **`func.sum(...)`** → le pide a PostgreSQL que sume. El filtro toma solo los gastos de ese usuario, de esa categoría, de tipo `"gasto"` y **del mes actual**.
- **`mes_transaccion` y `mes_actual` (Sesión 21)** → convierten la fecha del gasto y la de hoy (`func.now()`) en "año-mes", por ejemplo `2026-12`, y se comparan. Se incluye el año para no mezclar diciembre de un año con el de otro.
- **`.scalar()`** → devuelve **un solo valor**. ⚠️ Sin los paréntesis devuelve el método y sale el error `'method'`.
- **`if gastado is None`** → si no hay gastos, la suma devuelve `None`, no 0; hay que convertirlo.
- **`if presupuesto.limite > 0`** → protege contra la división por cero.
- **El orden de los `if`** → primero `>= 100`, luego `>= 80`. Al revés, un 120% caería en "cerca".

Los cuatro endpoints (`POST`, `GET`, `PUT` y `DELETE` sobre `/presupuestos`) siguen el molde de transacciones, con el mismo doble filtro de seguridad. Los que devuelven datos pasan por `calcular_estado_presupuesto(...)`. El `GET` usa una comprensión de lista:

```python
return [calcular_estado_presupuesto(p, db) for p in presupuestos]
```

> **Corregido en la Sesión 21:** antes sumaba los gastos de todas las fechas y el presupuesto nunca volvía a cero. Los gastos de meses anteriores no se borran; solo dejan de contar.

**El módulo de metas — CRUD, aportes y fondo de emergencia (Sesiones 14-16):**

```python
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
```

- **No recibe `db`** → todo sale de los datos que la meta ya tiene; no consulta la BD.
- **`if falta < 0`** → evita mostrar un faltante negativo.

Endpoints de metas:
- **`POST /metas`** y **`GET /metas`** → crear y listar, con el molde conocido.
- **`PUT /metas/{meta_id}`** y **`DELETE /metas/{meta_id}`** → editar y borrar. El `PUT` **no toca `ahorrado`**: el progreso se conserva aunque cambien el objetivo o el plazo.
- **`POST /metas/{meta_id}/aportar`** → **acción de negocio**, no CRUD. Suma el monto a lo ahorrado, rechaza montos `<= 0` con `400` y limita el total al objetivo.
- **`POST /metas/calcular-fondo-emergencia`** → **calculadora pura**: no lleva `db`. Devuelve `objetivo = gastos × meses de colchón` y `cuota = objetivo ÷ plazo`. Valida que los tres datos sean mayores a cero y exige token.

El corazón de `aportar`:

```python
meta_db.ahorrado = meta_db.ahorrado + aporte.monto

if meta_db.ahorrado > meta_db.objetivo:
    meta_db.ahorrado = meta_db.objetivo
```

**El módulo de análisis — datos para las gráficas (Sesión 17):**

Tres endpoints de solo consulta bajo el prefijo `/analisis/...`. **No crean tablas**: suman y agrupan las transacciones existentes, siempre filtradas por usuario.

```python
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
```

- **`resumen`** → dos sumas (ingresos y gastos) y su resta, que es el saldo.
- **`.group_by(...)`** → agrupa las filas antes de sumar: un total **por cada** categoría o mes, en vez de uno global.
- **`func.to_char(fecha, "YYYY-MM")`** → función de PostgreSQL que reduce la fecha a "año-mes", para que todo un mes caiga en el mismo grupo.
- **`.order_by(mes)`** → ordena los meses. Con el formato `YYYY-MM`, el orden alfabético coincide con el cronológico.
- **`lista.sort(key=lambda x: x["total"], reverse=True)`** → ordena de mayor a menor. El `lambda` dice "usa el campo `total` como criterio".
- **`sum()` de Python vs. `func.sum` de SQL** → el primero suma una lista que ya está en memoria; el segundo lo calcula la base de datos.

---

## 7. Conceptos clave aprendidos

**Framework** — un kit de herramientas y estructura ya hechos para construir algo sin empezar de cero. FastAPI es un framework.

**API** — el "mesero" que comunica dos programas (frontend ↔ backend).

**Endpoint** — una ruta de la API (ej. `/registro`) que ejecuta una función cuando se le llama.

**Métodos HTTP** — `GET` para *leer* datos, `POST` para *crear*, `PUT` para *actualizar/modificar*, `DELETE` para *borrar*. La ruta + el método definen el endpoint (misma dirección con distinto método = endpoint distinto).

**Parámetro en la ruta** — un hueco variable en la dirección, escrito entre llaves: `/transacciones/{transaccion_id}`. Sirve para apuntar a **un recurso específico** (la transacción 5, la 12…). FastAPI captura ese valor en el parámetro de la función del mismo nombre.

**CRUD** — las cuatro operaciones básicas sobre datos: **C**reate (crear), **R**ead (leer), **U**pdate (actualizar), **D**elete (borrar). Cada una es un endpoint con su método HTTP.

**Códigos de estado HTTP:**
- `200` OK · `201` Created (creado con éxito) · `204` No Content (éxito sin nada que devolver, ej. al borrar)
- `400` Bad Request (petición incorrecta) · `401` Unauthorized (credenciales/token inválidos) · `404` Not Found (recurso no existe)
- `422` Validation Error (datos con formato inválido) · `500` error interno del servidor (fallo en el código; el detalle está en la terminal)

**ORM (Object-Relational Mapping)** — puente que permite trabajar con clases de Python en lugar de escribir SQL a mano. SQLAlchemy es el ORM.

**Modelo vs. Esquema** — el modelo (`models.py`) define cómo se *guardan* los datos; el esquema (`schemas.py`) define cómo *viajan* por la API.

**Hasheo de contraseñas** — transformación de una sola vía e irreversible. Nunca se guarda la contraseña real; solo su hash. Se verifica volviendo a hashear y comparando. `pwdlib` con Argon2 lo maneja, incluido el "salt" (texto aleatorio para que claves iguales tengan hashes distintos).

**JWT (JSON Web Token)** — un "pase" firmado que el servidor entrega tras verificar la identidad una vez. En cada petición futura, el usuario lo presenta en lugar de la contraseña (como la manilla de un concierto). Tiene tres partes (`header.payload.firma`). La firma se genera con una clave secreta y hace el token imposible de falsificar. Los tokens caducan por seguridad.

**Endpoint protegido** — una ruta que solo responde si se presenta un token válido. Se logra agregando la dependencia del "portero" (`obtener_usuario_actual`). Si el token falta o es inválido, el endpoint nunca se ejecuta.

**Llave foránea (ForeignKey)** — una columna que guarda el `id` de un registro de otra tabla, creando una conexión real entre ambas (ej. cada transacción guarda el `usuario_id` de su dueño). Es lo que hace posible una app multiusuario: cada dato "pertenece" a alguien.

**relationship (SQLAlchemy)** — atajo de código para navegar una llave foránea sin escribir consultas manuales (ej. `usuario.transacciones` o `transaccion.usuario`). No crea columnas; solo da comodidad. `back_populates` conecta las dos puntas de la relación.

**Doble filtro de seguridad** — al buscar un recurso que pertenece a un usuario (editar/borrar una transacción), se filtra por el `id` del recurso **y** por el `usuario_id` del token. Así nadie puede tocar datos de otro usuario aunque conozca el `id`.

**Variables de entorno (`.env`)** — los secretos (contraseñas, claves) viven separados del código, en un archivo que Git ignora. El código los referencia por nombre con `os.getenv()`.

**Dependencia (FastAPI)** — una función (como `get_db`) que FastAPI ejecuta automáticamente antes de un endpoint para proveerle algo (una sesión de BD).

**Lógica de negocio** — las reglas propias de la app, más allá de guardar y leer (por ejemplo, "si pasas del 80% del límite, avisa").

**Campos calculados** — datos que no se guardan, sino que se obtienen al consultar (porcentaje, cuota, estado). Así nunca quedan desactualizados.

**Función de agregación (`func.sum`)** — pide a la base de datos una operación sobre muchas filas y devuelve un solo resultado. Se usa con `.scalar()`.

**Agrupación (`.group_by`)** — divide las filas en grupos y aplica la agregación a cada uno. Es la base de los reportes.

**Endpoint de acción** — una ruta que ejecuta una operación del negocio en vez de un CRUD, como `/metas/{meta_id}/aportar`.

**`Base` vs. `BaseModel`** — `Base` (SQLAlchemy) es para las tablas de `models.py`; `BaseModel` (Pydantic) es para los esquemas de `schemas.py`.

**`localhost` vs. IP local** — `localhost` (`127.0.0.1`) siempre es "este mismo aparato". Para el celular, `localhost` es el celular; por eso la app usa la IP del PC en la red.

**Puerto** — la "puerta" en la que atiende cada servidor dentro del mismo PC: el backend en el 8000, Metro en el 8081 y PostgreSQL en el 5432.

**`git stash`** — un "cajón" que guarda cambios sin hacer commit. Útil cuando `git pull` se detiene para no sobrescribir trabajo local.

Los conceptos propios de la app móvil (componentes, estado, `fetch`) están en la sección 11.

**Buenas prácticas adoptadas:**
- Separar responsabilidades por archivo.
- No repetirse (funciones reutilizables como las de `security.py`).
- Verificar antes de subir (`git status` para no filtrar el `.env`).
- Copia de seguridad antes de tocar archivos de configuración.
- Leer los errores de abajo hacia arriba (la última línea suele decir el qué y el dónde).

---

## 8. Comandos de referencia rápida

**Entorno virtual:**
```powershell
python -m venv venv            # crear
.\venv\Scripts\Activate.ps1    # activar
deactivate                     # desactivar
```

**Servidor:**
```powershell
uvicorn main:app --reload --host 0.0.0.0   # arrancar, visible para el celular (Ctrl+C para detener)
```

**Librerías:**
```powershell
pip install -r requirements.txt   # instalar todo desde la lista
pip freeze > requirements.txt     # regenerar la lista
```

**App móvil** (en la carpeta `finanzas-app-movil`):
```powershell
npm install                       # instalar librerías (equipo nuevo)
npx expo start                    # encender Metro y mostrar el QR
ipconfig                          # ver la IP local del PC (Dirección IPv4)
```

**Git (rutina diaria):**
```powershell
git pull                          # bajar cambios (al empezar)
git status                        # ver qué cambió
git add .                         # preparar cambios
git commit -m "mensaje"           # tomar la foto
git push                          # subir (al terminar)
git log --oneline                 # ver historial de commits
```

**URLs útiles (con el servidor corriendo):**
- `http://127.0.0.1:8000` → la app
- `http://127.0.0.1:8000/docs` → documentación interactiva (Swagger UI)

---

## 9. Estado actual y próximos pasos

### ✅ Completado
- [x] Entorno de desarrollo (Python, Node, Git, VS Code, PostgreSQL) en dos equipos
- [x] Repositorio Git + GitHub conectado
- [x] Conexión FastAPI ↔ PostgreSQL (SQLAlchemy + psycopg2)
- [x] Tabla `usuarios` creada vía ORM
- [x] Registro de usuarios con hasheo de contraseñas (Argon2)
- [x] Manejo de secretos con `.env`
- [x] Login con generación de tokens JWT
- [x] Migración del proyecto a un segundo equipo
- [x] **Autenticación completa** → verificación de token + endpoint protegido `/perfil`
- [x] **Módulo de transacciones — CRUD completo** (crear, listar, editar, borrar) con relación a usuarios y seguridad multiusuario
- [x] **Presupuestos** → CRUD completo con alertas (ok / cerca / excedido)
- [x] **Metas de ahorro** → CRUD, aportes y calculadora de fondo de emergencia
- [x] **Análisis** → resumen, gasto por categoría y gasto por mes
- [x] **🎉 Backend completo: los cinco módulos**
- [x] Proyecto móvil creado con Expo SDK 54 y probado en un celular Android
- [x] **Pantalla de Login conectada al backend** ("¡Login exitoso!" desde el celular)
- [x] **Sesión completa** → token cifrado en el celular, revisión al abrir la app y Cerrar sesión
- [x] Navegación Login → Inicio
- [x] Presupuestos calculados solo con los gastos del mes actual
- [x] **Dashboard (Inicio)** → saldo, alerta, presupuesto del mes y movimientos recientes
- [x] **Agregar ingresos y gastos** desde el celular, con teclado numérico propio
- [x] **Pantalla de Presupuestos** con sus tres estados (verde, ámbar, rojo)
- [x] **Metas completo** → lista, nueva meta, detalle con anillo y aportes, calculadora de fondo de emergencia

### 🔨 Próximos pasos (app móvil)
1. **Análisis** → `/analisis/por-mes` y `/analisis/por-categoria`. Decidir antes si "por categoría" cuenta solo el mes actual (hoy suma todas las fechas).
2. **Barra inferior del diseño**: cinco destinos con el **+** en el centro (hoy flota en Inicio).
3. **Ajustes**: modo claro/oscuro y mover ahí Cerrar sesión.
4. **Pulido visual**: fuentes del diseño (Space Mono, Bricolage Grotesque, Hanken Grotesk) y el brillo lima de la tarjeta de saldo.

### 📌 Pendientes por revisar
- **Orden de las metas:** `GET /metas` no tiene `order_by`; PostgreSQL puede cambiar el orden después de una actualización, y con él la tarjeta héroe. Arreglo: `.order_by(models.Meta.id)` en el backend.
- **Historial de aportes y "Mes sin aporte":** el diseño los muestra, pero el backend solo guarda el total ahorrado. Requiere una tabla de aportes.
- **"Recordar aporte cada mes":** el diseño lo trae en Nueva meta; se dejó fuera porque el backend no lo guarda.
- **Crear y editar presupuestos** desde la app: el diseño no muestra esa pantalla; hoy se crean desde `/docs`.
- **Tocar el banner o la tarjeta de presupuesto en Inicio** debería llevar a Presupuestos (aún no conectado).
- **Datos de prueba:** hay dos metas "Fondo de emergencia" (la de `/docs` y la de la calculadora).
- **Token vencido con la app abierta:** cada pantalla ya lo maneja enviando al Login cuando el backend responde `401`.
- **Cerrar sesión** está en Inicio de forma provisional; se moverá a Ajustes.
- **Avisos de `npm audit`:** no correr `npm audit fix --force`; se resuelven al actualizar a un SDK nuevo de Expo antes de publicar.
- **Pantalla del celular de prueba:** posible retención de imagen en la tarjeta oscura; revisar al probar en otro celular.

---

## 10. Registro de sesiones

> Aquí anotamos qué se hizo en cada sesión, para tener memoria del avance.

### Sesiones 1-3 — Configuración del entorno
- Instalación de herramientas base, configuración de Git.
- Creación del repo `finanzas-app`, primer commit.
- Entorno virtual + `.gitignore`.

### Sesión 4 — Primer endpoint FastAPI
- Instalación de FastAPI + Uvicorn.
- `main.py` con el endpoint `GET /` ("Hola, mi backend funciona").
- Descubrimiento de la documentación interactiva (`/docs`).

### Sesión 5 — Conexión a PostgreSQL
- Instalación de PostgreSQL + creación de la base `finanzas`.
- Instalación de SQLAlchemy + psycopg2.
- `database.py` (motor, sesión, `get_db`).
- `models.py` con la tabla `Usuario`.

### Sesión 6 — Registro de usuarios
- Hasheo de contraseñas con `pwdlib[argon2]` → `security.py`.
- Esquemas Pydantic (`UsuarioCrear`, `UsuarioRespuesta`) → `schemas.py`.
- Endpoint `POST /registro` + primer usuario creado (201).
- Manejo de secretos: `.env` + `python-dotenv`.
- Commit: "Agregar conexión a PostgreSQL y registro de usuarios con hasheo".

### Sesión 7 — Migración al segundo equipo (PC de mesa)
- Generación de `requirements.txt`.
- Clonado del proyecto, recreación del venv, instalación desde `requirements.txt`.
- Restablecimiento de la contraseña olvidada de PostgreSQL (editando `pg_hba.conf` a modo `trust` y revirtiendo).
- Recreación del `.env` y la base `finanzas` en el equipo nuevo.

### Sesión 8 — Login con JWT
- Concepto de tokens JWT (analogía de la manilla del concierto).
- Instalación de PyJWT + generación de `SECRET_KEY`.
- Función `crear_access_token` en `security.py`.
- Esquemas `UsuarioLogin` y `Token`.
- Endpoint `POST /login` + primer token generado (200).
- Creación de este documento de documentación.
- Agregado del Anexo A (guía de instalación desde cero).

### Sesión 9 — Verificación de token y endpoint protegido
- Función `verificar_access_token` en `security.py` (lee y valida un token).
- El "portero" `obtener_usuario_actual` en `main.py` (dependencia que extrae el token, lo verifica y devuelve el usuario).
- Endpoint protegido `GET /perfil` + botón "Authorize" en `/docs`.
- **Autenticación cerrada por completo.**
- Errores resueltos leyendo el mensaje: `NameError` (faltaba `security_scheme`) y una importación incompleta.

### Sesión 10 — Módulo de transacciones (crear + listar)
- Concepto de CRUD y de relaciones entre tablas.
- Modelo `Transaccion` con llave foránea (`usuario_id`) y `relationship`.
- Esquemas `TransaccionCrear` y `TransaccionRespuesta`.
- Endpoints `POST /transacciones` (crear) y `GET /transacciones` (listar), protegidos y con filtro por usuario.
- Error `500` resuelto leyendo el Traceback (campo `descripcion` con tilde en el esquema).

### Sesión 11 — CRUD de transacciones completo
- Concepto de parámetros en la ruta (`/transacciones/{transaccion_id}`).
- Endpoint `PUT /transacciones/{id}` (editar) con doble filtro de seguridad.
- Endpoint `DELETE /transacciones/{id}` (borrar) con código `204`.
- **CRUD de transacciones completo (las cuatro operaciones).**
- Configuración de identidad de Git en el PC de mesa (`git config`).
- Actualización de este documento con todo lo de las sesiones 9-11.

### Sesión 12 — Presupuestos (crear + listar con alertas)
- Modelo `Presupuesto` y esquemas con campos calculados.
- Primera **lógica de negocio**: función `calcular_estado_presupuesto` con `func.sum`.
- Estados de alerta: ok / cerca / excedido (80% / 100%).
- Endpoints `POST` y `GET /presupuestos`.
- Error `TypeError: 'method'` resuelto (faltaban los paréntesis en `.scalar()`).

### Sesión 13 — Presupuestos (editar + borrar)
- Endpoints `PUT` y `DELETE /presupuestos/{id}`.
- **CRUD de presupuestos completo.**

### Sesión 14 — Metas: modelo
- Modelo `Meta` (nombre, objetivo, meses, ahorrado con `default=0.0`).
- Tabla `metas` creada.

### Sesión 15 — Metas: esquemas, CRUD base y aportes
- Esquemas de metas con campos calculados (cuota, porcentaje, falta).
- Función `calcular_estado_meta` (sin `db`).
- Endpoints `POST` y `GET /metas`.
- Endpoint de acción `POST /metas/{id}/aportar` (con validación y tope al objetivo).
- Errores resueltos: `BaseModel` pegado en `models.py` por error, e indentación del `return`.

### Sesión 16 — Metas: fondo de emergencia y remate
- Calculadora `POST /metas/calcular-fondo-emergencia` (no toca la BD).
- Endpoints `PUT` y `DELETE /metas/{id}`.
- **Módulo de metas completo.**

### Sesión 17 — Análisis y arranque de la app móvil
- Endpoints `/analisis/resumen`, `/analisis/por-categoria` y `/analisis/por-mes`.
- **🎉 Backend completo: los cinco módulos.**
- Decisión de frontend: **React Native + Expo** (app nativa).
- Creación del proyecto `finanzas-app-movil` (SDK 54) y primera app corriendo en el celular con el QR.

### Sesión 18 — Pantalla de Login
- Componentes, estado (`useState`), eventos y estilos con los colores del diseño.
- El botón todavía imprimía los datos en la consola.
- Commit: "Crear pantalla de login con campos y estado".

### Sesión 19 — Conexión del Login con el backend (17 de noviembre de 2026)
- `fetch` a `/login` usando la IP local del PC y el backend con `--host 0.0.0.0`.
- La app mostró "datos incorrectos": la conexión funcionaba, faltaba un usuario en la base de ese equipo.
- Estos cambios quedaron sin commit en el PC de mesa.

### Sesión 20 — Login exitoso desde el celular (15 de diciembre de 2026)
- PC de mesa: proyecto en `E:\Proyectos\App Finanzas`. Se recreó el venv, que apuntaba a la carpeta anterior en `C:`.
- `git pull` bloqueado por los cambios sin commit: resuelto con `git stash` y recuperando la versión local.
- Usuario de prueba registrado desde `/docs` (`201`).
- Expo Go incompatible: se instaló la versión para SDK 54 desde `expo.dev/go`.
- **"¡Login exitoso! 🎉" desde el celular.**
- Commit: "Conectar login con el backend mediante fetch".
- Este documento se puso al día: se recuperaron las sesiones 12 a 17 y se agregó la sección de la app móvil.

### Sesión 21 — Sesión guardada y presupuestos por mes (17 de diciembre de 2026)
- Instalación de `expo-secure-store` y archivo `services/sesion.ts` (guardar, obtener y borrar el token).
- Dirección del backend en un solo archivo: `constants/api.ts`.
- Login movido a `app/login.tsx`; `app/(tabs)/index.tsx` pasa a ser Inicio.
- "Portero" en `app/(tabs)/_layout.tsx`, que valida el token con `/perfil`.
- Botón provisional de Cerrar sesión en Inicio.
- Backend: `calcular_estado_presupuesto` ahora cuenta solo el mes actual. Probado pasando un gasto al mes anterior desde pgAdmin: de 700.000 ("excedido") bajó a 400.000 ("cerca").
- Error resuelto: `401` en `/docs` por pegar el token con comillas en Authorize.
- Commits de la app: "Guardar token de sesion con expo-secure-store" y "Agregar navegacion Login-Inicio, revision de sesion y cerrar sesion".

### Sesión 22 — Dashboard, transacciones, Presupuestos y Metas (27 de diciembre de 2026)
- Celular de prueba restablecido de fábrica; Expo Go para SDK 54 instalado desde `expo.dev/go`.
- `services/api.ts` con `pedirConToken` (GET y POST con token, manejo del `401`) y `utils/formato.ts` (`formatoCOP` y `abreviarCOP`).
- **Dashboard**: tarjeta de saldo, banner de alerta, presupuesto del mes y movimientos recientes, con `Promise.all`.
- **Modal para agregar transacciones** (`components/modal-transaccion.tsx`) con selector Gasto/Ingreso, teclado propio y chips de categoría; el Inicio se recarga al guardar.
- Refactor: `utils/presupuestos.ts` con lo compartido entre Inicio y Presupuestos.
- **Pantalla de Presupuestos** y pestaña en la barra; se quitó `explore.tsx`.
- **Metas**: lista con tarjeta héroe, `app/nueva-meta.tsx`, detalle `app/meta/[id].tsx` con anillo SVG y aporte, y `app/fondo-emergencia.tsx` con deslizador.
- Librerías nuevas: `react-native-svg` y `@react-native-community/slider`.
- Errores resueltos: código pegado en el `_layout.tsx` equivocado (app en blanco), pestaña "explore" que seguía apareciendo porque el archivo existía, aviso de TypeScript por rutas tipadas (se quita reiniciando Expo) y terminal abierta en `C:\WINDOWS\system32` en vez de la carpeta del proyecto.
- 9 commits en `finanzas-app-movil`, de "Dashboard: tarjeta de saldo con datos del backend" a "Calculadora de fondo de emergencia".

---

## 11. App móvil (Expo)

Vive en su propio repositorio, `finanzas-app-movil`. Es el "comedor" del restaurante: muestra las pantallas y le hace los pedidos al backend.

### Las piezas

- **React Native** → permite crear apps de celular con componentes escritos en TypeScript.
- **Expo** → el kit que rodea a React Native y evita configurar Android Studio para empezar.
- **SDK 54** → la versión de Expo del proyecto.
- **Metro** → el servidor que empaqueta el código y se lo envía al celular. Se enciende con `npx expo start`.
- **Expo Go** → la app del celular que recibe ese código y lo muestra. Su SDK **debe coincidir** con el del proyecto.
- **TypeScript (`.tsx`)** → JavaScript con tipos. La `x` indica que el archivo contiene elementos visuales.

### Estructura del proyecto

```
finanzas-app-movil/
├── app/                        # Las pantallas: cada archivo es una ruta
│   ├── _layout.tsx             # Marco general (Stack): pantallas una sobre otra
│   ├── login.tsx               # Login
│   ├── nueva-meta.tsx          # Crear una meta
│   ├── fondo-emergencia.tsx    # Calculadora de fondo de emergencia
│   ├── modal.tsx               # Pantalla de ejemplo de la plantilla
│   ├── meta/
│   │   └── [id].tsx            # Detalle de una meta (ruta dinámica)
│   └── (tabs)/                 # Pantallas con barra inferior
│       ├── _layout.tsx         # El "portero" y las pestañas
│       ├── index.tsx           # Inicio (dashboard)
│       ├── presupuestos.tsx    # Presupuestos
│       └── metas.tsx           # Metas
├── components/
│   └── modal-transaccion.tsx   # Hoja para agregar ingresos y gastos
├── constants/                  # api.ts (dirección del backend) y colores
├── services/                   # sesion.ts (el token) y api.ts (peticiones con token)
├── utils/                      # formato.ts (pesos) y presupuestos.ts (colores y alertas)
├── hooks/                      # Funciones reutilizables de React (plantilla)
├── assets/                     # Imágenes e íconos
├── node_modules/               # Librerías (NO se sube a GitHub)
├── app.json                    # Configuración de Expo
├── package.json                # Lista de librerías y comandos
└── package-lock.json           # Versiones exactas instaladas
```

**Librerías agregadas al proyecto** (siempre con `npx expo install`, que escoge la versión compatible con el SDK 54):

| Librería | Para qué |
|---|---|
| `expo-secure-store` | Guardar el token cifrado |
| `react-native-svg` | Dibujar el anillo de progreso de las metas |
| `@react-native-community/slider` | El deslizador de la calculadora |

**Equivalencias con el backend:**

| Backend (Python) | App móvil (JavaScript) |
|---|---|
| `venv/` | `node_modules/` |
| `requirements.txt` | `package.json` |
| `pip install -r requirements.txt` | `npm install` |
| `uvicorn main:app --reload` | `npx expo start` |

**Expo Router** convierte los archivos de `app/` en pantallas. `index.tsx` es la inicial de su carpeta, `_layout.tsx` envuelve a las demás, y los paréntesis de `(tabs)` agrupan pantallas sin aparecer en la ruta.

> El Login está **fuera** de `(tabs)`, por eso no muestra la barra inferior. Lo que no es pantalla (`services/`, `constants/`) va fuera de `app/`, porque Expo Router convierte en ruta todo lo que haya ahí.

### 📄 `constants/api.ts` — La dirección del backend

```ts
export const URL_API = 'http://192.168.1.77:8000';
```

- Es el **único lugar** con la IP. Si cambia la red o el equipo, se corrige solo aquí.

### 📄 `services/sesion.ts` — La caja fuerte del token

```ts
import * as SecureStore from 'expo-secure-store';

const CLAVE_TOKEN = 'token';

export async function guardarToken(token: string) {
  await SecureStore.setItemAsync(CLAVE_TOKEN, token);
}

export async function obtenerToken() {
  return await SecureStore.getItemAsync(CLAVE_TOKEN);
}

export async function borrarToken() {
  await SecureStore.deleteItemAsync(CLAVE_TOKEN);
}
```

- **`expo-secure-store`** → guarda datos **cifrados** en el celular.
- **`CLAVE_TOKEN`** → la etiqueta con la que se guarda; las tres funciones usan la misma.
- **`obtenerToken`** → devuelve `null` si no hay token.
- **`export`** → permite usar las funciones desde otros archivos.

### 📄 `app/login.tsx` — La pantalla de Login

```tsx
import { useRouter } from 'expo-router';
import { useState } from 'react';
import { StyleSheet, Text, TextInput, TouchableOpacity, View } from 'react-native';

import { URL_API } from '@/constants/api';
import { guardarToken } from '@/services/sesion';

export default function LoginScreen() {
  const router = useRouter();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  async function manejarLogin() {
    try {
      const respuesta = await fetch(`${URL_API}/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: email,
          password: password,
        }),
      });

      const datos = await respuesta.json();

      if (respuesta.ok) {
        await guardarToken(datos.access_token);
        router.replace('/');
      } else if (respuesta.status === 422) {
        alert('Revisa que el correo esté bien escrito');
      } else {
        alert('Error: ' + datos.detail);
      }
    } catch (error) {
      console.log('Error en el login:', error);
      alert('No se pudo iniciar sesión. Revisa la conexión con el servidor');
    }
  }

  return (
    <View style={styles.container}>
      <Text style={styles.titulo}>Mis Finanzas</Text>
      <Text style={styles.subtitulo}>Inicia sesión para continuar</Text>

      <TextInput
        style={styles.input}
        placeholder="Correo electrónico"
        value={email}
        onChangeText={setEmail}
        autoCapitalize="none"
        keyboardType="email-address"
      />

      <TextInput
        style={styles.input}
        placeholder="Contraseña"
        value={password}
        onChangeText={setPassword}
        secureTextEntry={true}
      />

      <TouchableOpacity style={styles.boton} onPress={manejarLogin}>
        <Text style={styles.botonTexto}>Iniciar sesión</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    paddingHorizontal: 24,
    backgroundColor: '#EAEAED',
  },
  titulo: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#1F6F5C',
    textAlign: 'center',
  },
  subtitulo: {
    fontSize: 16,
    color: '#85858C',
    textAlign: 'center',
    marginTop: 8,
    marginBottom: 32,
  },
  input: {
    backgroundColor: '#FFFFFF',
    borderRadius: 14,
    padding: 16,
    fontSize: 16,
    marginBottom: 16,
    borderWidth: 1,
    borderColor: '#E1E1E5',
  },
  boton: {
    backgroundColor: '#1F6F5C',
    borderRadius: 14,
    padding: 16,
    alignItems: 'center',
    marginTop: 8,
  },
  botonTexto: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: 'bold',
  },
});
```

**Importaciones:**
- **`useState`** (de `react`) → la "memoria" de la pantalla.
- **`View`** → una caja para agrupar elementos. **`Text`** → todo texto va dentro de este componente.
- **`TextInput`** → campo para escribir. **`TouchableOpacity`** → elemento tocable que se aclara al presionarlo; es el botón.
- **`StyleSheet`** → organiza los estilos.
- **`useRouter`** → permite cambiar de pantalla desde el código.
- **`@/`** → significa "desde la raíz del proyecto".

**El componente y su estado:**
- **`export default function LoginScreen()`** → una pantalla es una función que devuelve lo que se ve. `export default` permite que Expo Router la encuentre.
- **`const [email, setEmail] = useState('')`** → crea un dato (`email`) y la función para cambiarlo (`setEmail`), con un texto vacío al inicio. Al llamar a `setEmail`, la pantalla se redibuja sola.

**`manejarLogin`, la conexión con el backend:**
- **`async` / `await`** → la respuesta de la red tarda. `await` espera el resultado sin congelar la pantalla, y solo se usa dentro de una función `async`.
- **``fetch(`${URL_API}/login`, {...})``** → hace la petición HTTP. Las comillas invertidas permiten insertar variables con `${...}`, como el f-string de Python.
- **`method: 'POST'`** → el mismo método que define `@app.post("/login")`.
- **`'Content-Type': 'application/json'`** → avisa que los datos van en formato JSON.
- **`JSON.stringify({...})`** → convierte el objeto en texto JSON. Los nombres `email` y `password` deben ser iguales a los del esquema `UsuarioLogin`.
- **`await respuesta.json()`** → convierte la respuesta en un objeto utilizable.
- **`respuesta.ok`** → verdadero si el código está entre 200 y 299.
- **`datos.access_token`** → el token JWT; `guardarToken` lo deja cifrado en el celular.
- **`router.replace('/')`** → va a Inicio y **reemplaza** el Login en el historial, para que el botón Atrás no regrese a él.
- **`respuesta.status === 422`** → el correo tiene mal formato. Se maneja aparte porque ahí `detail` es una lista, no un texto.
- **`datos.detail`** → el mensaje del `HTTPException` del backend.
- **`try / catch`** → `catch` atrapa los fallos de conexión (servidor apagado, otra red) o al guardar el token. Un `401` no entra ahí: el servidor sí respondió, y lo maneja el `else`.

> 🔒 El token **nunca** se imprime en la consola: quien lo tenga puede entrar a la cuenta mientras siga vigente.

**Lo que se ve (`return`):**
- **`value={email}` + `onChangeText={setEmail}`** → el campo muestra el estado y lo actualiza con cada letra.
- **`autoCapitalize="none"`** → evita la mayúscula automática en el correo.
- **`keyboardType="email-address"`** → muestra el teclado con `@`.
- **`secureTextEntry={true}`** → oculta la contraseña.
- **`onPress={manejarLogin}`** → ejecuta la función al tocar. Va **sin paréntesis**: se entrega la función; con `()` se ejecutaría al dibujar la pantalla.

**Estilos:**
- Se parecen a CSS, pero en JavaScript: `backgroundColor` en vez de `background-color`, y números sin `px`.
- **`flex: 1`** → ocupa toda la pantalla. **`justifyContent: 'center'`** → centra en vertical.
- **`borderRadius: 14`** → esquinas redondeadas.
- Colores del diseño: verde `#1F6F5C`, fondo `#EAEAED`, texto apagado `#85858C` y bordes `#E1E1E5`.

### 📄 `app/(tabs)/_layout.tsx` — El portero

Envuelve todas las pantallas con barra inferior, así que un solo control las protege a todas. Es el equivalente de `Depends(obtener_usuario_actual)` en el backend.

```tsx
type EstadoSesion = 'revisando' | 'dentro' | 'fuera';

export default function TabLayout() {
  const colorScheme = useColorScheme();
  const [estado, setEstado] = useState<EstadoSesion>('revisando');

  useEffect(() => {
    async function revisarSesion() {
      try {
        const token = await obtenerToken();

        if (token === null) {
          setEstado('fuera');
          return;
        }

        const respuesta = await fetch(`${URL_API}/perfil`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        if (respuesta.ok) {
          setEstado('dentro');
          return;
        }

        if (respuesta.status === 401) {
          await borrarToken();
        }
        setEstado('fuera');
      } catch (error) {
        console.log('Error al revisar la sesión:', error);
        setEstado('fuera');
      }
    }

    revisarSesion();
  }, []);

  if (estado === 'revisando') {
    return (
      <View style={{ flex: 1, justifyContent: 'center', backgroundColor: '#EAEAED' }}>
        <ActivityIndicator size="large" color="#1F6F5C" />
      </View>
    );
  }

  if (estado === 'fuera') {
    return <Redirect href="/login" />;
  }

  // ...después sigue el <Tabs> con las pestañas
}
```

- **`type EstadoSesion`** → limita el estado a esos tres textos; otro valor se marca como error.
- **`useEffect(() => {...}, [])`** → ejecuta la revisión **una vez**, al aparecer la pantalla. Los corchetes vacíos significan "no la repitas".
- **`` Authorization: `Bearer ${token}` ``** → así se presenta el token. `HTTPBearer` lo lee de ahí. `Bearer` lleva un espacio después.
- **`401`** → el token venció o no es válido, y se borra.
- **`ActivityIndicator`** → la rueda de carga mientras responde el backend.
- **`<Redirect href="/login" />`** → envía al Login en vez de dibujar las pestañas.
- Si el backend está apagado, se muestra el Login, pero el token **no** se borra.

Las pestañas (Sesión 22):

```tsx
  return (
    <Tabs
      screenOptions={{
        tabBarActiveTintColor: '#1A1A1D',
        tabBarInactiveTintColor: '#85858C',
        headerShown: false,
        tabBarButton: HapticTab,
      }}>
      <Tabs.Screen
        name="index"
        options={{
          title: 'Inicio',
          tabBarIcon: ({ color }) => <MaterialIcons size={24} name="home" color={color} />,
        }}
      />
      <Tabs.Screen
        name="presupuestos"
        options={{
          title: 'Presup.',
          tabBarIcon: ({ color }) => <MaterialIcons size={24} name="track-changes" color={color} />,
        }}
      />
      <Tabs.Screen
        name="metas"
        options={{
          title: 'Metas',
          tabBarIcon: ({ color }) => <MaterialIcons size={24} name="favorite" color={color} />,
        }}
      />
    </Tabs>
```

- **`name="presupuestos"`** → debe coincidir con el nombre del archivo, sin la extensión.
- **`MaterialIcons`** → íconos de Android: `home`, `track-changes` (diana) y `favorite` (corazón).
- **Colores** → pestaña activa en tinta `#1A1A1D` y las demás en gris `#85858C`, como el diseño.
- ⚠️ **Todo archivo dentro de `(tabs)` se vuelve pestaña**, aunque no esté en esta lista. Por eso hubo que borrar `explore.tsx`.

### 📄 `services/api.ts` — Peticiones con token

```ts
import { URL_API } from '@/constants/api';
import { borrarToken, obtenerToken } from '@/services/sesion';

export class SesionVencidaError extends Error {}

type Opciones = {
  method?: string;
  body?: unknown;
};

export async function pedirConToken(ruta: string, opciones: Opciones = {}) {
  const token = await obtenerToken();

  if (token === null) {
    throw new SesionVencidaError();
  }

  const respuesta = await fetch(`${URL_API}${ruta}`, {
    method: opciones.method ?? 'GET',
    headers: {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json',
    },
    body: opciones.body !== undefined ? JSON.stringify(opciones.body) : undefined,
  });

  if (respuesta.status === 401) {
    await borrarToken();
    throw new SesionVencidaError();
  }

  if (!respuesta.ok) {
    throw new Error(`El servidor respondió ${respuesta.status}`);
  }

  if (respuesta.status === 204) {
    return null;
  }

  return await respuesta.json();
}
```

- **Para qué** → cada pantalla pide datos con token. En vez de repetir el `fetch` con `Authorization`, se escribe una vez, como el `obtener_usuario_actual` del backend.
- **`opciones: Opciones = {}`** → segundo parámetro opcional, como `descripcion: str | None = None` en Python. Sin él hace un GET.
- **`body?: unknown`** → los datos a enviar; `JSON.stringify` los convierte en texto.
- **`class SesionVencidaError extends Error {}`** → un tipo de error propio, para que la pantalla distinga "sesión vencida, ve al Login" de "el servidor falló".
- **`throw`** → lanza el error, como `raise` en Python.
- **`204`** → respuesta sin contenido (al borrar); `.json()` fallaría, por eso se devuelve `null`.

### 📄 `utils/formato.ts` — Montos en pesos

```ts
export function formatoCOP(valor: number) {
  const signo = valor < 0 ? '-' : '';
  const entero = Math.round(Math.abs(valor)).toString();
  const conPuntos = entero.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  return `${signo}$${conPuntos}`;
}

export function abreviarCOP(valor: number) {
  if (valor >= 1000000) {
    const millones = (valor / 1000000).toFixed(1).replace('.0', '').replace('.', ',');
    return `$${millones}M`;
  }
  if (valor >= 1000) {
    return `$${Math.round(valor / 1000)}k`;
  }
  return `$${Math.round(valor)}`;
}
```

- **`formatoCOP`** → `700000` → `$700.000`. No se usa `toLocaleString('es-CO')` porque algunos Android no aplican bien el formato colombiano.
- **La expresión regular** `\B(?=(\d{3})+(?!\d))` pone un punto cada tres cifras desde la derecha.
- **`abreviarCOP`** → montos cortos para las metas: `$1,2M`, `$300k`. `toFixed(1)` deja un decimal, se quita el `.0` sobrante y se cambia el punto por coma.

### 📄 `utils/presupuestos.ts` — Colores y alertas compartidos

```ts
import { formatoCOP } from '@/utils/formato';

export type Presupuesto = {
  id: number;
  categoria: string;
  limite: number;
  gastado: number;
  porcentaje: number;
  estado: string;
};

export type Alerta = {
  tipo: 'roja' | 'ambar';
  mensaje: string;
};

export function colorPorPorcentaje(porcentaje: number) {
  if (porcentaje >= 100) {
    return '#D45F4D';
  }
  if (porcentaje >= 80) {
    return '#DD9F38';
  }
  return '#3E8C5C';
}

export function buscarAlerta(presupuestos: Presupuesto[]): Alerta | null {
  const excedido = presupuestos.find((p) => p.porcentaje >= 100);
  if (excedido) {
    return {
      tipo: 'roja',
      mensaje: `⚠ ${excedido.categoria}: te pasaste ${formatoCOP(excedido.gastado - excedido.limite)}`,
    };
  }

  const cerca = presupuestos.find((p) => p.porcentaje >= 80);
  if (cerca) {
    return {
      tipo: 'ambar',
      mensaje: `${cerca.categoria}: te quedan ${formatoCOP(cerca.limite - cerca.gastado)} este mes`,
    };
  }

  return null;
}
```

- Lo usan Inicio y Presupuestos. Antes vivía dentro de Inicio; moverlo aquí sin cambiar lo que se ve se llama **refactorizar**.
- **`colorPorPorcentaje`** → la regla del diseño: `≥100` rojo, `≥80` ámbar, si no verde. Primero la condición más restrictiva.
- **`.find(...)`** → devuelve el primer elemento que cumple la condición, o `undefined`.
- **`buscarAlerta`** → primero busca una categoría excedida (roja); si no hay, una cerca (ámbar); si no, `null`.

### 📄 `app/(tabs)/index.tsx` — Inicio (dashboard)

Carga cuatro cosas al tiempo y las dibuja en tarjetas: saldo, alerta, presupuesto del mes y movimientos.

```tsx
  async function cargarDatos() {
    try {
      const [datosPerfil, datosResumen, datosPresupuestos, datosTransacciones] =
        await Promise.all([
          pedirConToken('/perfil'),
          pedirConToken('/analisis/resumen'),
          pedirConToken('/presupuestos'),
          pedirConToken('/transacciones'),
        ]);
      setPerfil(datosPerfil);
      setResumen(datosResumen);
      setPresupuestos(datosPresupuestos);
      setTransacciones(datosTransacciones);
    } catch (e) {
      if (e instanceof SesionVencidaError) {
        router.replace('/login');
        return;
      }
      console.log('Error al cargar el inicio:', e);
      setError('No se pudieron cargar tus datos');
    }
  }
```

- **`type Resumen`, `Perfil`, `Transaccion`** → la forma de los datos que llegan, igual que los esquemas del backend.
- **`Promise.all([...])`** → hace las cuatro peticiones **al mismo tiempo** y espera a que terminen todas.
- **`cargarDatos` fuera del `useEffect`** → para poder llamarla otra vez después de guardar una transacción.
- **`useState<Perfil | null>(null)`** → `null` significa "todavía no llega"; mientras tanto se muestra la ruedita.

```tsx
  const totalLimite = presupuestos.reduce((suma, p) => suma + p.limite, 0);
  const totalGastado = presupuestos.reduce((suma, p) => suma + p.gastado, 0);
  const porcentajeTotal = totalLimite > 0 ? Math.round((totalGastado / totalLimite) * 100) : 0;
  const colorTotal = colorPorPorcentaje(porcentajeTotal);
  const alerta = buscarAlerta(presupuestos);

  const recientes = [...transacciones]
    .sort((a, b) => new Date(b.fecha).getTime() - new Date(a.fecha).getTime())
    .slice(0, 5);
```

- **`.reduce((suma, p) => suma + p.limite, 0)`** → suma un campo de toda la lista, empezando en 0; como `sum()` en Python.
- **`condición ? a : b`** → un `if` en una línea; evita dividir por cero.
- **`[...transacciones]`** → copia la lista antes de ordenarla, porque el estado de React no se modifica directamente.
- **`.sort(...)`** → de la más nueva a la más vieja; `getTime()` convierte la fecha en milisegundos. Se ordena aquí porque el endpoint no tiene `order_by`.
- **`.slice(0, 5)`** → solo las 5 más recientes.

En la pantalla:
- **`{alerta !== null && (...)}`** → dibuja el banner solo si hay alerta.
- **`recientes.map((t) => ...)`** → una fila por transacción; **`key={t.id}`** le da a React un identificador único por fila.
- **`COLORES_CATEGORIA[t.categoria] ?? '#85858C'`** → el color de la categoría, o gris si no está en la lista.
- **La barra de progreso** → dos cajas: la gris de fondo y la de color con `width` en porcentaje. `Math.min(..., 100)` evita que se salga.
- **El botón `+`** → `position: 'absolute'` lo deja flotando fijo en la esquina; un `View` envuelve el `ScrollView` para que no se desplace con la lista.
- **`cerrarSesion`** → primero borra el token y luego va al Login (provisional, se moverá a Ajustes).

### 📄 `components/modal-transaccion.tsx` — Agregar ingresos y gastos

Es un **componente**, no una pantalla: por eso va en `components/`. Inicio lo usa así:

```tsx
      <ModalTransaccion
        visible={modalVisible}
        onCerrar={() => setModalVisible(false)}
        onGuardado={transaccionGuardada}
      />
```

```tsx
  function presionarTecla(tecla: string) {
    if (tecla === '⌫') {
      setMonto(monto.slice(0, -1));
      return;
    }

    if (monto === '' && tecla.startsWith('0')) {
      return;
    }

    const nuevoMonto = monto + tecla;
    if (nuevoMonto.length > MAX_DIGITOS) {
      return;
    }

    setMonto(nuevoMonto);
  }
```

- **`Props`** → lo que el componente recibe. `onCerrar` y `onGuardado` son **funciones** que Inicio le entrega para que el modal le avise. `() => void` = "función que no recibe ni devuelve nada".
- **`Modal`** con `animationType="slide"` → la hoja sube desde abajo; `onRequestClose` responde al botón Atrás.
- **El monto como texto** → el teclado va pegando dígitos; solo se convierte con `Number(monto)` al mostrarlo y guardarlo.
- **`presionarTecla`** → `⌫` borra con `slice(0, -1)`; no deja empezar en 0 ni pasar de 10 dígitos.
- **Cambiar de tipo borra la categoría** → "Comida" no es válida para un ingreso.
- **`disabled={guardando}`** → evita que un doble toque cree la transacción dos veces.
- **`finally`** → se ejecuta siempre, salga bien o mal.
- **Teclado en cuadrícula** → `width: '33.33%'` + `flexWrap: 'wrap'`: tres teclas por fila.
- **Pendiente del diseño** → al guardar un gasto debería ir a Presupuestos; hoy se queda en Inicio y lo recarga.

### 📄 `app/(tabs)/presupuestos.tsx` — Presupuestos

```tsx
  useFocusEffect(
    useCallback(() => {
      cargarPresupuestos();
    }, [])
  );
```

- **`useFocusEffect`** → a diferencia de `useEffect`, carga los datos **cada vez que entras a la pestaña**. Si agregas un gasto en Inicio y vienes aquí, ya se ve.
- **`useCallback`** → `useFocusEffect` lo pide para no crear la función en cada dibujo; van juntos.
- **Tarjeta roja** → solo para las categorías que pasan del 100%, con "⚠ Te pasaste $X".

### 📄 `app/(tabs)/metas.tsx` — Metas

- **`metas.map((meta, indice) => ...)`** → `map` también da la posición; la primera (`indice === 0`) es la **tarjeta héroe**: fondo oscuro y barra lima.
- **`borderStyle: 'dashed'`** → el borde punteado de "+ Nueva meta de ahorro".
- **`router.push('/nueva-meta')`** → abre una pantalla **encima**; a diferencia de `replace`, deja Metas en el historial para volver.
- **`` router.push(`/meta/${meta.id}`) ``** → abre el detalle de esa meta.

### 📄 `app/nueva-meta.tsx` — Crear una meta

```tsx
  const objetivoNumero = Number(objetivo);
  const mesesNumero = Number(meses);
  const cuota = objetivoNumero > 0 && mesesNumero > 0 ? objetivoNumero / mesesNumero : 0;
```

- **`<Stack.Screen options={{ title: 'Nueva meta' }} />`** → pone el título desde la propia pantalla, sin tocar el `_layout.tsx` general. La barra trae la flecha para volver.
- **La cuota no es un estado, es un cálculo** → se recalcula en cada dibujo, así cambia mientras escribes. Regla del diseño: `objetivo ÷ meses`.
- **`soloDigitos`** → `texto.replace(/\D/g, '')` borra todo lo que no sea número.
- **`keyboardType="number-pad"`** → teclado numérico del celular.
- **`router.back()`** → al crearla vuelve a Metas, que recarga sola con `useFocusEffect`.

### 📄 `app/meta/[id].tsx` — Detalle de una meta

**Ruta dinámica**: los corchetes dicen que esa parte de la dirección es variable. `/meta/5` y `/meta/12` abren el mismo archivo, como `/metas/{meta_id}` en el backend.

```tsx
function AnilloProgreso({ porcentaje }: { porcentaje: number }) {
  const progreso = Math.min(porcentaje, 100) / 100;
  const espacioVacio = CIRCUNFERENCIA * (1 - progreso);

  return (
    <Svg width={TAMANO} height={TAMANO}>
      <Circle
        cx={TAMANO / 2}
        cy={TAMANO / 2}
        r={RADIO}
        stroke="#E3E3E8"
        strokeWidth={GROSOR}
        fill="none"
      />
      {progreso > 0 && (
        <Circle
          cx={TAMANO / 2}
          cy={TAMANO / 2}
          r={RADIO}
          stroke="#1F6F5C"
          strokeWidth={GROSOR}
          fill="none"
          strokeDasharray={CIRCUNFERENCIA}
          strokeDashoffset={espacioVacio}
          strokeLinecap="round"
          transform={`rotate(-90 ${TAMANO / 2} ${TAMANO / 2})`}
        />
      )}
    </Svg>
  );
}
```

- **`useLocalSearchParams`** → lee el `id` de la dirección. Llega como texto, por eso se compara con `Number(id)`.
- **El backend no tiene `GET /metas/{id}`** → la pantalla pide la lista y busca la meta con `.find(...)`.
- **El anillo con SVG** → dos círculos: el gris es la pista; el verde es una línea punteada con un solo guion del largo de la circunferencia, y `strokeDashoffset` deja vacía la parte que falta.
- **`rotate(-90 ...)`** → el círculo empieza a dibujarse a las 3 del reloj; girarlo lo hace arrancar a las 12.
- **Aportar** → `POST /metas/{id}/aportar` con la cuota mensual; la respuesta ya trae la meta actualizada y se usa directo con `setMeta`.
- Si la meta está cumplida, el botón se desactiva y dice "¡Meta cumplida!".

### 📄 `app/fondo-emergencia.tsx` — Calculadora de fondo de emergencia

```tsx
  const gastosNumero = Number(gastos);
  const objetivo = gastosNumero * mesesColchon;
  const cuota = objetivo / plazo;
```

- **El cálculo se hace en la app**, no con `/metas/calcular-fondo-emergencia`, para que cambie en vivo sin una petición por cada movimiento. La fórmula es la misma del backend.
- **`Slider`** → `minimumValue={3}`, `maximumValue={36}`, `step={1}`; `onValueChange={setPlazo}` actualiza mientras se arrastra.
- **Chips de colchón** → salen de `OPCIONES_COLCHON = [3, 6, 9, 12]`; `flex: 1` los reparte en partes iguales.
- **"Crear como meta"** → crea una meta **nueva** llamada "Fondo de emergencia"; no modifica una existente.

### 📄 `app/_layout.tsx` — El marco general

Se agregó una línea para que el Login no muestre la barra superior con el título:

```tsx
<Stack.Screen name="login" options={{ headerShown: false }} />
```

> Hay **dos** `_layout.tsx`: el de `app/` ordena las pantallas una sobre otra (`Stack`) y el de `app/(tabs)/` arma las pestañas (`Tabs`). ⚠️ Antes de pegar código, revisa la ruta encima del editor (`app > _layout.tsx` o `app > (tabs) > _layout.tsx`). Si el código de las pestañas va al general, la app queda en blanco.

### El viaje completo de un login

1. El usuario escribe y `useState` guarda cada campo.
2. Al tocar el botón, `fetch` envía el JSON al backend por el Wi-Fi.
3. FastAPI valida los datos con `UsuarioLogin`.
4. El backend busca el correo en PostgreSQL y compara la contraseña con su hash.
5. Si coincide, responde `200` con el token; si no, `401`.
6. La app guarda el token cifrado y pasa a Inicio, o muestra el error.
7. Al volver a abrir la app, el portero revisa el token con `/perfil`: si sirve, entra directo; si venció, pide iniciar sesión.

### Encender todo para trabajar

Se necesitan **dos terminales abiertas a la vez**:

| Terminal | Carpeta | Comando |
|---|---|---|
| 1. Backend | `finanzas-app` (con el venv activo) | `uvicorn main:app --reload --host 0.0.0.0` |
| 2. App | `finanzas-app-movil` | `npx expo start` |

1. Verifica la IP con `ipconfig`. Si cambió, actualízala en `constants/api.ts`.
2. Abre `http://LA_IP:8000` en el navegador del celular; debe salir "Hola, mi backend funciona".
3. Escanea el QR con Expo Go.

### Errores frecuentes

| Lo que sale | Causa probable | Solución |
|---|---|---|
| "No se pudo iniciar sesión. Revisa la conexión con el servidor" | Backend apagado, IP cambiada u otra red | Revisar `uvicorn`, `ipconfig` y el Wi-Fi |
| Abre en el PC pero no en el celular | Falta `--host 0.0.0.0` o lo bloquea el Firewall | Permitir el acceso en redes privadas |
| "Email o contraseña incorrectos" | El usuario no existe en la base de **ese** equipo | Registrarlo desde `/docs` |
| "Project is incompatible with this version of Expo Go" | Expo Go es de otro SDK | Instalar la del SDK 54 desde `https://expo.dev/go` y desactivar su actualización automática |
| "Port 8081 is being used by another process" | Hay otro Expo encendido | Aceptar el 8082 con `Y` y escanear el QR nuevo |
| `401` en `/docs` después de autorizarse | El token se pegó con comillas o ya venció | Authorize → Logout y pegarlo sin comillas |
| No encuentra una librería después de `git pull` | `node_modules` no viaja por GitHub | Correr `npm install` |
| App en blanco después de cambiar un `_layout.tsx` | Código pegado en el `_layout.tsx` equivocado | Revisar la ruta encima del editor y restaurar el general |
| Aparece una pestaña que no está en el `_layout` | Hay un archivo dentro de `(tabs)` | Borrar el archivo (por ejemplo, `explore.tsx`) |
| Línea roja en `router.push('/ruta-nueva')` | Las rutas tipadas aún no conocen la pantalla nueva | Reiniciar Expo o **TypeScript: Restart TS Server** |
| "No apps connected" al presionar `r` | El celular no está conectado a Expo | Escanear el QR en Expo Go |
| `uvicorn` o `Activate.ps1` no se reconoce | La terminal está en otra carpeta (por ejemplo, `C:\WINDOWS\system32`) | `cd` a la carpeta del proyecto o usar la terminal de VS Code |
| "32 vulnerabilities" al instalar | Reporte de `npm audit` sobre dependencias | No correr `npm audit fix --force` |

---

## Anexo A — Instalación de herramientas desde cero

Guía paso a paso para dejar un equipo Windows completamente listo, partiendo de cero. Útil para configurar un tercer equipo o para consulta futura. Instala en **este orden**.

> **Consejo general:** después de instalar cada herramienta, **cierra y vuelve a abrir** cualquier terminal o VS Code que tuvieras abierto, para que reconozca el nuevo programa. Muchos "no se reconoce el comando" se deben a no haber reabierto la terminal.

### A.1 — Python

Python es el lenguaje en el que está escrito todo el backend.

1. Entra a **https://www.python.org/downloads/**
2. Descarga la última versión estable (**Python 3.14.x**). El botón amarillo grande suele ofrecer la correcta para Windows.
3. Ejecuta el instalador `.exe`.
4. **⚠️ EL PASO MÁS IMPORTANTE:** en la primera pantalla del instalador, marca la casilla de abajo **"Add python.exe to PATH"** (Agregar Python al PATH) **antes** de continuar. Sin esto, el comando `python` no funcionará en la terminal y tendrás que reinstalar.
5. Haz clic en **"Install Now"** y espera a que termine.
6. **Verifica** abriendo una terminal nueva:
   ```powershell
   python --version
   ```
   Debe responder `Python 3.14.x`.

### A.2 — Node.js

Node.js se necesita para el frontend futuro (React) y sus herramientas.

1. Entra a **https://nodejs.org/**
2. Descarga la versión **LTS** (Long Term Support). En 2026 es **Node.js 24 LTS** — es la recomendada para proyectos nuevos por su estabilidad y soporte largo. **No** descargues la "Current" (26), que es para experimentar.
3. Ejecuta el instalador `.msi`.
4. Da **Next** en todas las pantallas aceptando los valores por defecto (el instalador de Node agrega el PATH automáticamente, no tienes que marcar nada especial). Acepta la licencia.
5. En una pantalla puede ofrecerte instalar "Tools for Native Modules" — puedes **dejarla sin marcar**; no la necesitas para este proyecto.
6. **Verifica** en una terminal nueva:
   ```powershell
   node --version    # debe mostrar v24.x.x
   npm --version     # debe mostrar un número (npm viene incluido con Node)
   ```
   > Si `npm` da un error sobre ejecución de scripts, corre el comando de la sección "Arreglar PowerShell" y vuelve a probar.

### A.3 — Git

Git es el control de versiones; GitHub es donde se guarda el repositorio en la nube.

1. Entra a **https://git-scm.com/downloads** y descarga la versión para Windows.
2. Ejecuta el instalador. Tiene **muchas** pantallas de opciones; para un principiante, **acepta todos los valores por defecto** dando Next. Los defaults de Git son sensatos.
3. Un default útil que ya viene marcado: el editor por defecto suele ser Vim; si quieres, puedes cambiarlo a VS Code en esa pantalla, pero no es obligatorio.
4. **Verifica** en una terminal nueva:
   ```powershell
   git --version
   ```
   Debe responder `git version 2.xx.x`.
5. **Configura tu identidad** (una sola vez por equipo):
   ```powershell
   git config --global user.name "Tu Nombre"
   git config --global user.email "tucorreo@ejemplo.com"
   ```
   > Usa el mismo correo con el que creas/tienes tu cuenta de GitHub.

**Crear la cuenta de GitHub** (si no la tienes): entra a **https://github.com**, regístrate con tu correo, y verifícalo. La primera vez que hagas un `git push` o `git clone` desde un equipo, se abrirá el navegador para que inicies sesión y autorices — es normal y solo pasa una vez por equipo.

### A.4 — VS Code

VS Code es el editor donde escribes el código.

1. Entra a **https://code.visualstudio.com/** y descarga la versión para Windows.
2. Ejecuta el instalador. En la pantalla de "Tareas adicionales", conviene marcar:
   - ✅ **"Agregar al PATH"** (suele venir marcado) → te permite abrir carpetas con `code .` desde la terminal.
   - ✅ **"Agregar acción "Abrir con Code" al menú contextual"** (opcional pero cómodo) → te deja abrir carpetas con clic derecho.
3. Termina la instalación y ábrelo.
4. **Extensión recomendada:** dentro de VS Code, ve al panel de extensiones (ícono de cuadritos a la izquierda, o `Ctrl+Shift+X`), busca **"Python"** (la de Microsoft) e instálala. Da resaltado de sintaxis, autocompletado y detección del entorno virtual.
5. **Verifica** en una terminal nueva:
   ```powershell
   code --version
   ```

### A.5 — PostgreSQL + pgAdmin

PostgreSQL es el motor de base de datos; pgAdmin es su interfaz visual.

1. Entra a **https://www.postgresql.org/download/windows/** y haz clic en "Download the installer" (instalador oficial de EDB).
2. Descarga la versión estable más reciente (**PostgreSQL 18** en 2026). **No** descargues versiones "Beta".
3. Ejecuta el `.exe`. Ve dando **Next**, pero presta atención a estas cuatro pantallas:
   - **Select Components:** marca ✅ PostgreSQL Server, ✅ pgAdmin 4, ✅ Command Line Tools. Puedes desmarcar Stack Builder.
   - **Password (⚠️ la más importante):** define la contraseña del superusuario `postgres` y **anótala en un lugar seguro de inmediato**. La necesitarás para pgAdmin y para el `.env`. *(Olvidarla obliga a un proceso de recuperación editando `pg_hba.conf` — ver Sesión 7.)*
   - **Port:** déjalo en **5432** (el estándar).
   - **Locale:** deja "Default locale".
4. Termina la instalación (tarda unos minutos).
5. **Verifica:** abre **pgAdmin**, conéctate a tu servidor con la contraseña de `postgres`, y confirma que entras.

> **Recomendación multi-equipo:** usa la **misma contraseña de `postgres`** en todos tus equipos. Así el `.env` es casi idéntico y te evitas confusiones.

### Orden de verificación final

Con todo instalado, una terminal nueva debe responder a los cuatro comandos:
```powershell
python --version    # Python 3.14.x
node --version      # v24.x.x
git --version       # git version 2.xx.x
code --version      # 1.xxx.x
```
Y pgAdmin debe permitirte conectar al servidor PostgreSQL. Si todo eso funciona, el equipo está listo para clonar el proyecto (ver sección 5).

---

*Fin del documento. Se continuará en la próxima sesión.* 🚀