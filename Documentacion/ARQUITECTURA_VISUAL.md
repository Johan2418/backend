# 🎨 Arquitectura: Antes vs Después

## 📊 Diagrama de Arquitectura

### ❌ ANTES (SQLAlchemy + SQLite)

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend                             │
│                      React + Axios                           │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP Requests
                       │ (sin token o con JWT manual)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                     FastAPI Backend                          │
│                                                               │
│  ┌─────────────┐   ┌──────────────┐   ┌─────────────┐      │
│  │   Routes    │───│   Security   │───│    CRUD     │      │
│  │ (endpoints) │   │  JWT Manual  │   │ (ORM logic) │      │
│  └─────────────┘   └──────────────┘   └──────┬──────┘      │
│                           │                    │              │
│                    ┌──────▼────────┐          │              │
│                    │ python-jose   │          │              │
│                    │ passlib       │          │              │
│                    │ bcrypt        │          │              │
│                    └───────────────┘          │              │
│                                               │              │
│                                      ┌────────▼────────┐     │
│                                      │  SQLAlchemy ORM  │     │
│                                      │  Session/Engine  │     │
│                                      └────────┬─────────┘     │
└──────────────────────────────────────────────┼──────────────┘
                                               │
                                      ┌────────▼─────────┐
                                      │   SQLite File    │
                                      │    app.db        │
                                      │  (o PostgreSQL)  │
                                      └──────────────────┘
```

**Problemas:**
- ⚠️ Autenticación manual (errores, vulnerabilidades)
- ⚠️ Sin seguridad a nivel de base de datos
- ⚠️ ORM complejo con N+1 queries
- ⚠️ SQLite no escalable para producción
- ⚠️ Migraciones manuales (Alembic)

---

### ✅ DESPUÉS (Supabase)

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend                             │
│                   React + Axios + JWT                        │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP Requests
                       │ Authorization: Bearer <token>
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                     FastAPI Backend                          │
│                                                               │
│  ┌─────────────┐   ┌──────────────┐   ┌─────────────┐      │
│  │   Routes    │───│   Security   │───│    CRUD     │      │
│  │ (endpoints) │   │get_current_  │   │  (Supabase  │      │
│  └─────────────┘   │    user()    │   │  queries)   │      │
│                    └──────┬───────┘   └──────┬──────┘      │
│                           │                   │              │
│                           │                   │              │
│                    ┌──────▼───────────────────▼──────┐      │
│                    │     Supabase Client             │      │
│                    │   supabase.create_client()      │      │
│                    └──────┬──────────────────────────┘      │
└───────────────────────────┼──────────────────────────────────┘
                            │ HTTPS + JWT
                            │ (API Key + Auth Token)
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    SUPABASE CLOUD                            │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │               Supabase Auth (GoTrue)                 │   │
│  │  • JWT Token Management                              │   │
│  │  • Password Hashing (bcrypt automático)              │   │
│  │  • Email Verification                                │   │
│  │  • OAuth Providers (Google, GitHub, etc)             │   │
│  └──────────────────┬───────────────────────────────────┘   │
│                     │                                        │
│  ┌──────────────────▼───────────────────────────────────┐   │
│  │           PostgREST API Layer (Automática)           │   │
│  │  • REST API generada automáticamente                 │   │
│  │  • Filtros, ordenamiento, paginación                 │   │
│  │  • JWT verification                                  │   │
│  └──────────────────┬───────────────────────────────────┘   │
│                     │                                        │
│  ┌──────────────────▼───────────────────────────────────┐   │
│  │     PostgreSQL Database (Administrado)               │   │
│  │                                                       │   │
│  │  ┌─────────────────────────────────────────────┐    │   │
│  │  │  Row Level Security (RLS) Policies           │    │   │
│  │  │  • auth.uid() = user_id                      │    │   │
│  │  │  • Seguridad a nivel de fila                 │    │   │
│  │  │  • Previene acceso no autorizado             │    │   │
│  │  └─────────────────────────────────────────────┘    │   │
│  │                                                       │   │
│  │  📊 Tablas:                                          │   │
│  │  • users (UUID PK)                                   │   │
│  │  • habitos (UUID PK, user_id FK)                     │   │
│  │  • registros_diarios (UUID PK, habito_id FK)         │   │
│  │  • rachas (UUID PK, habito_id FK)                    │   │
│  │  • recordatorios (UUID PK, habito_id FK)             │   │
│  │  • logros (UUID PK)                                  │   │
│  │  • user_logro (UUID PK, user_id + logro_id FK)       │   │
│  │                                                       │   │
│  └───────────────────────────────────────────────────────┘   │
│                                                               │
│  ┌────────────────────────────────────────────────────────┐  │
│  │               Additional Features                       │  │
│  │  • Realtime Subscriptions (WebSocket)                  │  │
│  │  • Storage (File uploads)                              │  │
│  │  • Edge Functions (Serverless)                         │  │
│  │  • Dashboard (Visual DB editor)                        │  │
│  └────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

**Mejoras:**
- ✅ Autenticación robusta (Supabase Auth)
- ✅ RLS a nivel de base de datos
- ✅ PostgreSQL escalable y administrado
- ✅ API automática + queries optimizadas
- ✅ Dashboard visual para debugging
- ✅ Backups automáticos

---

## 🔄 Flujo de Autenticación

### ❌ ANTES (JWT Manual)

```
1. Usuario envía credenciales
   POST /auth/login {email, password}
        │
        ▼
2. Backend verifica en DB (SQLAlchemy)
   db.query(User).filter(email == email)
        │
        ▼
3. Backend compara contraseñas
   passlib.verify(password, hashed_password)
        │
        ▼
4. Backend genera JWT manualmente
   jwt.encode({sub: email}, SECRET_KEY)
        │
        ▼
5. Frontend recibe token
   {access_token: "eyJhbG...", token_type: "bearer"}
        │
        ▼
6. Frontend envía token en requests
   Authorization: Bearer eyJhbG...
        │
        ▼
7. Backend verifica token manualmente
   jwt.decode(token, SECRET_KEY)
        │
        ▼
8. Backend busca usuario en DB
   db.query(User).filter(email == decoded.sub)
```

**Puntos de falla:**
- SECRET_KEY mal configurada
- Token expiration mal manejado
- Bcrypt rounds inconsistentes
- Sin refresh token
- Sin email verification

---

### ✅ DESPUÉS (Supabase Auth)

```
1. Usuario envía credenciales
   POST /auth/login {email, password}
        │
        ▼
2. Backend delega a Supabase Auth
   client.auth.sign_in_with_password({email, password})
        │
        ▼
3. Supabase Auth verifica (interno)
   - Busca en auth.users
   - Verifica bcrypt hash (automático)
   - Genera JWT (interno)
        │
        ▼
4. Supabase retorna session
   {
     access_token: "eyJ...",
     refresh_token: "xyz...",
     user: {...}
   }
        │
        ▼
5. Frontend recibe y guarda tokens
   localStorage.setItem('access_token', token)
   localStorage.setItem('refresh_token', refresh)
        │
        ▼
6. Frontend envía token en requests
   Authorization: Bearer eyJ...
        │
        ▼
7. Backend verifica con Supabase
   client.auth.get_user(token)
        │
        ▼
8. Supabase verifica JWT (interno)
   - Verifica firma
   - Verifica expiración
   - Retorna user data
        │
        ▼
9. RLS policies se aplican automáticamente
   auth.uid() = user_id en todas las queries
```

**Ventajas:**
- ✅ Cero configuración de JWT
- ✅ Refresh token automático
- ✅ Email verification built-in
- ✅ OAuth providers fácil
- ✅ RLS garantiza seguridad

---

## 🔐 Row Level Security (RLS) en Acción

### Ejemplo: Obtener Hábitos del Usuario

#### ❌ ANTES (Lógica en Backend)
```python
# routes/habitos.py
@router.get("/habitos")
def get_habitos(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # CRUD debe filtrar por usuario manualmente
    habitos = crud.obtener_habitos_por_usuario(db, current_user.id)
    return habitos

# crud/habito.py
def obtener_habitos_por_usuario(db: Session, user_id: int):
    # Filtro manual - fácil olvidar
    return db.query(Habito).filter(Habito.usuario_id == user_id).all()
```

**Problema**: Si olvidas el filtro, expones datos de otros usuarios ⚠️

---

#### ✅ DESPUÉS (RLS en Base de Datos)
```python
# routes/habitos.py
@router.get("/habitos")
def get_habitos(
    client: Client = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # RLS aplica filtro automáticamente
    habitos = crud.obtener_habitos(client)  # Sin pasar user_id!
    return habitos

# crud/habito_supabase.py
def obtener_habitos(client: Client):
    # No necesitas filtrar manualmente
    # RLS policy garantiza que solo veas tus datos
    response = client.table("habitos").select("*").execute()
    return response.data
```

**RLS Policy (en Supabase)**:
```sql
CREATE POLICY "Users can view own habitos"
    ON habitos FOR SELECT
    USING (auth.uid()::text = user_id::text);
```

**Ventaja**: Imposible olvidar el filtro - la DB lo fuerza 🛡️

---

## 📦 Estructura de Archivos

### ❌ ANTES
```
backend/
├── app/
│   ├── core/
│   │   ├── database.py         # SQLAlchemy engine
│   │   ├── security.py         # JWT manual
│   │   └── deps.py             # get_db dependency
│   ├── models/                  # SQLAlchemy models
│   │   ├── user.py
│   │   ├── habito.py
│   │   └── ...
│   ├── crud/                    # ORM queries
│   │   ├── user.py
│   │   └── ...
│   └── routes/
└── app.db                       # SQLite file
```

### ✅ DESPUÉS
```
backend/
├── app/
│   ├── core/
│   │   ├── supabase_client.py   # Supabase client ✨
│   │   ├── security.py          # Supabase Auth ✨
│   │   └── config.py            # Env vars ✨
│   ├── models/                   # (Opcional - solo para typing)
│   ├── crud/                     # Supabase queries ✨
│   │   ├── user_supabase.py
│   │   ├── habito_supabase.py
│   │   └── ...
│   └── routes/                   # Actualizado ✨
├── .env                          # Variables ✨
├── .env.example                  # Template ✨
├── supabase_schema.sql           # Schema completo ✨
├── verificar_supabase.py         # Verificación ✨
├── MIGRACION_SUPABASE.md         # Guía ✨
├── QUICKSTART.md                 # Quick start ✨
└── RESUMEN_IMPLEMENTACION.md     # Resumen ✨
```

---

## 🎯 Resumen de Cambios Clave

| Componente | Antes | Después |
|------------|-------|---------|
| **Base de Datos** | SQLite local | PostgreSQL cloud |
| **ORM** | SQLAlchemy | Supabase Client (PostgREST) |
| **Auth** | JWT manual (jose) | Supabase Auth (GoTrue) |
| **Password Hashing** | passlib + bcrypt | Automático (Supabase) |
| **IDs** | Integer auto-increment | UUID gen_random_uuid() |
| **Seguridad** | Lógica en backend | RLS en base de datos |
| **Migraciones** | Alembic (manual) | SQL Editor (versionado) |
| **Monitoring** | Logs locales | Supabase Dashboard |
| **Escalabilidad** | Manual (infraestructura) | Automática (Supabase) |
| **Realtime** | No disponible | WebSocket built-in |

---

## 🚀 Próximos Pasos Visualizados

```
┌─────────────────────────────────────────────────────────────┐
│                    ESTADO ACTUAL                             │
│                                                               │
│  ✅ Schema SQL creado                                        │
│  ✅ Cliente Supabase configurado                             │
│  ✅ Autenticación refactorizada                              │
│  ✅ 2 CRUD ejemplos completos                                │
│  ✅ Documentación completa                                   │
│                                                               │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                  TAREAS PENDIENTES                           │
│                                                               │
│  ⏳ Refactorizar 5 CRUD restantes                            │
│  ⏳ Actualizar 7 archivos de routes                          │
│  ⏳ Actualizar frontend (interceptor + auth)                 │
│  ⏳ Ejecutar tests                                           │
│                                                               │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                  RESULTADO FINAL                             │
│                                                               │
│  ✅ Backend 100% con Supabase                                │
│  ✅ Autenticación robusta                                    │
│  ✅ RLS garantiza seguridad                                  │
│  ✅ Escalable para producción                                │
│  ✅ Dashboard visual para debugging                          │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

**Tiempo estimado para completar pendientes**: 4-6 horas
**Complejidad**: Media (siguiendo ejemplos provistos)
**Beneficio**: Alto (seguridad, escalabilidad, mantenibilidad)
