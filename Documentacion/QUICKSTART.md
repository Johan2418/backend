# ⚡ Quick Start: HabitTrack con Supabase

## 🎯 Inicio Rápido (5 minutos)

### Paso 1: Supabase Setup
```bash
# 1. Ve a https://supabase.com/dashboard
# 2. Crea proyecto "HabitTrack"
# 3. En SQL Editor, ejecuta: backend/supabase_schema.sql
# 4. Copia las credenciales de Settings > API
```

### Paso 2: Configurar Backend
```powershell
cd backend

# Crear .env con tus credenciales
Copy-Item .env.example .env
# Edita .env y pega tus SUPABASE_URL y SUPABASE_KEY

# Instalar dependencias
pip install -r requirements.txt

# Iniciar servidor
python main.py
```

### Paso 3: Crear Usuario Admin
```sql
-- En Supabase SQL Editor:
-- 1. Ir a Authentication > Users > Add User
--    Email: admin@habittrack.com
--    Password: Admin123!
--    Auto Confirm: ✅

-- 2. Ejecutar SQL:
UPDATE users 
SET es_admin = TRUE 
WHERE email = 'admin@habittrack.com';
```

### Paso 4: Probar API
```bash
# Abrir en navegador:
http://localhost:8000/docs

# Probar login:
POST /auth/login
{
  "email": "admin@habittrack.com",
  "contrasenia": "Admin123!"
}

# Copiar el access_token de la respuesta
# Hacer clic en "Authorize" en Swagger
# Pegar token: Bearer <tu_token_aqui>
```

---

## 📁 Archivos Importantes Creados

| Archivo | Descripción |
|---------|-------------|
| `supabase_schema.sql` | **EJECUTAR PRIMERO** - Crea todas las tablas |
| `MIGRACION_SUPABASE.md` | Guía completa de migración paso a paso |
| `SUPABASE_CHECKLIST.md` | Checklist de tareas en Supabase |
| `.env.example` | Template de variables de entorno |
| `app/core/supabase_client.py` | Cliente Supabase (reemplaza database.py) |
| `app/core/security.py` | Autenticación con Supabase Auth (refactorizado) |
| `app/routes/auth.py` | Endpoints login/register/logout (refactorizado) |
| `app/crud/user_supabase.py` | CRUD usuarios con Supabase (ejemplo) |
| `app/crud/habito_supabase.py` | CRUD hábitos con Supabase (ejemplo) |

---

## 🔑 Cambios Principales vs SQLAlchemy

### Autenticación
```python
# ❌ Antes (SQLAlchemy + JWT manual)
from app.core.security import crear_access_token
token = crear_access_token(data={"sub": user.email})

# ✅ Ahora (Supabase Auth)
auth_response = client.auth.sign_in_with_password({
    "email": email,
    "password": password
})
token = auth_response.session.access_token
```

### Queries
```python
# ❌ Antes (SQLAlchemy ORM)
habito = db.query(Habito).filter(Habito.habito_id == id).first()

# ✅ Ahora (Supabase Client)
response = client.table("habitos").select("*").eq("id", id).execute()
habito = response.data[0] if response.data else None
```

### IDs
```python
# ❌ Antes: INTEGER
habito_id: int = 123

# ✅ Ahora: UUID (string)
habito_id: str = "550e8400-e29b-41d4-a716-446655440000"
```

### Dependencies
```python
# ❌ Antes
from sqlalchemy.orm import Session
from app.core.deps import get_db

@router.get("/")
def endpoint(db: Session = Depends(get_db)):
    ...

# ✅ Ahora
from supabase import Client
from app.core.supabase_client import get_db
from app.core.security import get_current_user

@router.get("/")
def endpoint(
    client: Client = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    ...
```

---

## ⚠️ Tareas Pendientes (DEBES Completar)

### 1. Refactorizar CRUD Restantes
Los siguientes archivos necesitan ser convertidos a Supabase:

- [ ] `crud/registro_diario.py` → `crud/registro_diario_supabase.py`
- [ ] `crud/racha.py` → `crud/racha_supabase.py`
- [ ] `crud/recordatorio.py` → `crud/recordatorio_supabase.py`
- [ ] `crud/logro.py` → `crud/logro_supabase.py`
- [ ] `crud/user_logro.py` → `crud/user_logro_supabase.py`

**Patrón a seguir**: Copia la estructura de `user_supabase.py` o `habito_supabase.py`

### 2. Actualizar Rutas
Todas las rutas en `app/routes/` deben actualizarse:

- [ ] `routes/users.py` - Usar `crud/user_supabase.py`
- [ ] `routes/habitos.py` - Usar `crud/habito_supabase.py`
- [ ] `routes/registro_diario.py` - Usar CRUD Supabase
- [ ] `routes/rachas.py` - Usar CRUD Supabase
- [ ] `routes/recordatorios.py` - Usar CRUD Supabase
- [ ] `routes/logros.py` - Usar CRUD Supabase
- [ ] `routes/user_logros.py` - Usar CRUD Supabase

**Cambios en cada ruta:**
1. Importar `Client` en lugar de `Session`
2. Importar `get_current_user` para autenticación
3. Usar `client` en lugar de `db`
4. Cambiar IDs de `int` a `str` (UUID)
5. Filtrar por `user_id` con datos de `current_user`

### 3. Actualizar Frontend
El frontend necesita enviar tokens JWT:

```javascript
// services/api.js
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});
```

---

## 🧪 Testing Básico

```powershell
# Verificar instalación
pip list | Select-String supabase

# Probar conexión
python -c "from app.core.supabase_client import get_supabase_client; print(get_supabase_client())"

# Iniciar con logs
uvicorn main:app --reload --log-level debug
```

---

## 📚 Documentación de Referencia

- **Supabase Python**: https://supabase.com/docs/reference/python
- **Supabase Auth**: https://supabase.com/docs/guides/auth
- **Row Level Security**: https://supabase.com/docs/guides/auth/row-level-security
- **Guía completa**: `MIGRACION_SUPABASE.md`

---

## 🆘 Problemas Comunes

### "Import supabase could not be resolved"
```powershell
pip install supabase==2.3.4
```

### "SUPABASE_URL must be set"
```powershell
# Verifica que existe backend/.env
# Verifica que tiene las variables correctas
cat .env
```

### "Token inválido"
```powershell
# Verifica que el token se envía en header Authorization
# Formato: "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### "RLS policy violation"
```sql
-- Verifica que el usuario está autenticado
-- Verifica que las políticas RLS se ejecutaron
SELECT * FROM pg_policies;
```

---

## ✅ Verificación Final

Antes de usar en producción:

- [ ] ✅ Supabase project creado
- [ ] ✅ Schema SQL ejecutado (7 tablas)
- [ ] ✅ Políticas RLS verificadas
- [ ] ✅ Usuario admin creado
- [ ] ✅ Variables .env configuradas
- [ ] ✅ Dependencias instaladas
- [ ] ✅ Backend inicia sin errores
- [ ] ✅ Login funciona en /docs
- [ ] ✅ Crear hábito funciona
- [ ] ✅ Ver hábitos funciona
- [ ] ✅ Frontend conectado

---

¡Todo listo! 🎉 Ahora tienes HabitTrack funcionando con Supabase.
