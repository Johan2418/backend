# 🚀 Guía de Migración: HabitTrack Backend a Supabase

## 📋 Resumen de Cambios

Esta guía documenta la migración completa del backend de HabitTrack de SQLAlchemy + SQLite/PostgreSQL a **Supabase** (PostgreSQL administrado + Auth integrado).

### ✅ Cambios Implementados

1. **Schema SQL creado**: `supabase_schema.sql` con todas las tablas, relaciones, índices y políticas RLS
2. **Dependencias actualizadas**: `requirements.txt` con supabase-py
3. **Configuración**: `config.py` actualizado con variables de Supabase
4. **Cliente Supabase**: Nuevo módulo `supabase_client.py` reemplaza `database.py`
5. **Autenticación**: `security.py` y `routes/auth.py` refactorizados para Supabase Auth
6. **CRUD refactorizado**: Ejemplos de `user_supabase.py` y `habito_supabase.py`
7. **Main.py**: Eliminado create_tables y seeding automático

---

## 🎯 Pasos de Implementación

### **Paso 1: Crear Proyecto en Supabase**

1. Ve a [https://supabase.com](https://supabase.com) y crea una cuenta
2. Crea un nuevo proyecto:
   - **Nombre**: HabitTrack
   - **Región**: Elige la más cercana a tus usuarios
   - **Contraseña DB**: Guárdala en lugar seguro (no la necesitarás para el backend)
3. Espera 2-3 minutos mientras se crea el proyecto

### **Paso 2: Ejecutar Schema SQL**

1. En tu proyecto de Supabase, ve a **SQL Editor** (icono de base de datos)
2. Haz clic en **"New query"**
3. Copia y pega TODO el contenido de `backend/supabase_schema.sql`
4. Haz clic en **"Run"** (▶️)
5. Verifica que veas el mensaje: "Schema creation completed successfully!"
6. Ve a **Table Editor** y confirma que existen 7 tablas:
   - ✅ users
   - ✅ habitos
   - ✅ registros_diarios
   - ✅ rachas
   - ✅ recordatorios
   - ✅ logros
   - ✅ user_logro

### **Paso 3: Obtener Credenciales de Supabase**

1. En tu proyecto, ve a **Settings** (⚙️) > **API**
2. Copia estas dos credenciales:
   
   **SUPABASE_URL** (Project URL):
   ```
   https://tuproyecto.supabase.co
   ```
   
   **SUPABASE_KEY** (anon/public key):
   ```
   eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.ey...
   ```
   
   **SUPABASE_SERVICE_ROLE_KEY** (service_role key) - ⚠️ NUNCA expongas esta clave:
   ```
   eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.ey...
   ```

### **Paso 4: Configurar Variables de Entorno**

Crea o actualiza el archivo `.env` en `backend/`:

```env
# Supabase Configuration
SUPABASE_URL=https://tuproyecto.supabase.co
SUPABASE_KEY=tu_anon_key_aqui
SUPABASE_SERVICE_ROLE_KEY=tu_service_role_key_aqui

# CORS Origins (para el frontend)
BACKEND_CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000"]
```

⚠️ **IMPORTANTE**: Asegúrate de que `.env` esté en `.gitignore`

### **Paso 5: Instalar Dependencias Actualizadas**

```powershell
# Navegar al directorio backend
cd backend

# Crear/activar entorno virtual (recomendado)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Instalar dependencias nuevas
pip install -r requirements.txt
```

### **Paso 6: Crear Usuario Admin**

Supabase no permite seedeo automático por seguridad. Crea el admin manualmente:

**Opción A: Desde Supabase Dashboard**
1. Ve a **Authentication** > **Users**
2. Haz clic en **"Add user"** > **"Create new user"**
3. Completa:
   - Email: `admin@habittrack.com`
   - Password: `Admin123!` (o la que prefieras)
   - Auto Confirm User: ✅ Activado
4. Haz clic en **"Create user"**
5. Ve a **SQL Editor** y ejecuta:
   ```sql
   UPDATE users 
   SET es_admin = TRUE 
   WHERE email = 'admin@habittrack.com';
   ```

**Opción B: Usando API desde Python**
```python
from supabase import create_client

client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Registrar admin
response = client.auth.sign_up({
    "email": "admin@habittrack.com",
    "password": "Admin123!",
    "options": {"data": {"nombre": "Administrador"}}
})

# Hacer admin (necesitas service_role key)
admin_client = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)
admin_client.table("users").update({"es_admin": True}).eq("email", "admin@habittrack.com").execute()
```

### **Paso 7: Refactorizar Archivos CRUD Pendientes**

He creado ejemplos completos de:
- ✅ `crud/user_supabase.py`
- ✅ `crud/habito_supabase.py`

**DEBES refactorizar** (siguiendo el mismo patrón):
- ⏳ `crud/registro_diario.py` → `crud/registro_diario_supabase.py`
- ⏳ `crud/racha.py` → `crud/racha_supabase.py`
- ⏳ `crud/recordatorio.py` → `crud/recordatorio_supabase.py`
- ⏳ `crud/logro.py` → `crud/logro_supabase.py`
- ⏳ `crud/user_logro.py` → `crud/user_logro_supabase.py`

**Patrón de refactorización:**

❌ **SQLAlchemy (Antes)**:
```python
from sqlalchemy.orm import Session
from app.models.habito import Habito

def obtener_habito(db: Session, id_habito: int):
    return db.query(Habito).filter(Habito.habito_id == id_habito).first()
```

✅ **Supabase (Después)**:
```python
from supabase import Client

def obtener_habito(client: Client, id_habito: str):
    response = client.table("habitos").select("*").eq("id", id_habito).execute()
    return response.data[0] if response.data else None
```

### **Paso 8: Actualizar Rutas (Routes)**

Todas las rutas en `app/routes/` deben actualizarse:

**Cambios necesarios:**

1. **Importaciones:**
   ```python
   # ❌ Antes
   from sqlalchemy.orm import Session
   from app.core.deps import get_db
   from app.crud import habito as crud_habito
   
   # ✅ Después
   from supabase import Client
   from app.core.supabase_client import get_db
   from app.crud import habito_supabase as crud_habito
   from app.core.security import get_current_user
   ```

2. **Dependencies:**
   ```python
   # ❌ Antes
   @router.get("/habitos")
   def get_habitos(db: Session = Depends(get_db)):
       return crud_habito.obtener_habitos(db)
   
   # ✅ Después
   @router.get("/habitos")
   def get_habitos(
       client: Client = Depends(get_db),
       current_user: dict = Depends(get_current_user)
   ):
       return crud_habito.obtener_habitos_por_usuario(client, current_user["id"])
   ```

3. **IDs cambian de int a UUID string:**
   ```python
   # ❌ Antes
   @router.get("/habitos/{id_habito}")
   def get_habito(id_habito: int, db: Session = Depends(get_db)):
   
   # ✅ Después
   @router.get("/habitos/{id_habito}")
   def get_habito(id_habito: str, client: Client = Depends(get_db)):
   ```

### **Paso 9: Actualizar Frontend (API Calls)**

El frontend debe enviar el JWT token en cada petición:

```javascript
// frontend/src/services/api.js
const api = axios.create({
  baseURL: 'http://localhost:8000',
});

// Interceptor para agregar token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Login actualizado
export const login = async (email, password) => {
  const response = await api.post('/auth/login', {
    email,
    contrasenia: password
  });
  
  // Guardar tokens
  localStorage.setItem('access_token', response.data.access_token);
  localStorage.setItem('refresh_token', response.data.refresh_token);
  
  return response.data;
};

// Register nuevo endpoint
export const register = async (nombre, email, password) => {
  const response = await api.post('/auth/register', {
    nombre,
    email,
    contrasenia: password
  });
  return response.data;
};
```

### **Paso 10: Probar la Aplicación**

```powershell
# Terminal 1: Iniciar backend
cd backend
python main.py
# O con uvicorn:
uvicorn main:app --reload --host 127.0.0.1 --port 8000

# Terminal 2: Iniciar frontend
cd frontend
npm start
```

**Tests a realizar:**
1. ✅ Registro de nuevo usuario (`/auth/register`)
2. ✅ Login con usuario creado (`/auth/login`)
3. ✅ Crear un hábito (requiere token)
4. ✅ Ver mis hábitos (requiere token)
5. ✅ Actualizar hábito
6. ✅ Crear registro diario
7. ✅ Ver rachas

---

## 🔐 Seguridad: Row Level Security (RLS)

Las políticas RLS ya están configuradas en `supabase_schema.sql`. Esto garantiza:

✅ Los usuarios **SOLO pueden ver/editar sus propios datos**
✅ Los hábitos están aislados por usuario
✅ Los registros diarios solo son accesibles al dueño del hábito
✅ Los admins tienen acceso completo

**Ejemplo de política RLS:**
```sql
-- Los usuarios solo ven sus propios hábitos
CREATE POLICY "Users can view own habitos"
    ON habitos FOR SELECT
    USING (auth.uid()::text = user_id::text);
```

---

## 📊 Diferencias Clave: SQLAlchemy vs Supabase

| Aspecto | SQLAlchemy | Supabase |
|---------|-----------|----------|
| **IDs** | INTEGER auto-increment | UUID (gen_random_uuid()) |
| **Auth** | Manual (JWT + bcrypt) | Integrado (Supabase Auth) |
| **Contraseñas** | passlib + bcrypt manual | Automático en auth.users |
| **Queries** | ORM (.query().filter()) | Client API (.select().eq()) |
| **Relaciones** | SQLAlchemy relationships | Foreign Keys + JOIN queries |
| **Migraciones** | Alembic | SQL Editor / CLI |
| **Dependencias** | get_db() → Session | get_db() → Client |
| **Seguridad** | Lógica en backend | RLS en base de datos |

---

## ⚠️ Problemas Comunes y Soluciones

### ❌ Error: "SUPABASE_URL must be set"
**Solución**: Verifica que `.env` existe y tiene las variables correctas. Reinicia el servidor.

### ❌ Error: "Import supabase could not be resolved"
**Solución**: 
```powershell
pip install supabase==2.3.4
```

### ❌ Error: "Token inválido" en todas las peticiones
**Solución**: 
1. Verifica que el frontend envíe header: `Authorization: Bearer <token>`
2. El token debe obtenerse del endpoint `/auth/login`
3. Token expira después de 1 hora (usa refresh token)

### ❌ Error: "Row Level Security violated"
**Solución**: 
1. Verifica que las políticas RLS se ejecutaron correctamente
2. Si usas operaciones admin, usa `service_role_key` en lugar de `anon_key`
3. Verifica que el `user_id` del hábito coincide con el usuario autenticado

### ❌ Error: "Could not verify connection to Supabase"
**Solución**:
1. Verifica que `SUPABASE_URL` y `SUPABASE_KEY` son correctos
2. Verifica conexión a internet
3. El proyecto de Supabase está activo (no pausado)

---

## 🎯 Próximos Pasos Recomendados

1. **Completar CRUD refactorización**: Terminar los 5 archivos CRUD pendientes
2. **Actualizar todas las rutas**: Aplicar cambios de Session → Client
3. **Testing**: Crear tests unitarios con mocks de Supabase
4. **Migraciones de datos**: Si tienes DB SQLite existente, migrar datos
5. **Monitoring**: Configurar Supabase Dashboard para monitorear queries
6. **Optimización**: Agregar índices adicionales si necesario
7. **Backup**: Configurar backups automáticos en Supabase
8. **CI/CD**: Agregar migraciones a pipeline de deployment

---

## 📚 Recursos Adicionales

- 📖 [Documentación Supabase](https://supabase.com/docs)
- 🐍 [Supabase Python Client](https://github.com/supabase-community/supabase-py)
- 🔐 [Supabase Auth](https://supabase.com/docs/guides/auth)
- 🛡️ [Row Level Security](https://supabase.com/docs/guides/auth/row-level-security)
- 📊 [Supabase SQL Editor](https://supabase.com/docs/guides/database/overview)

---

## ✅ Checklist Final

Antes de considerar la migración completa:

- [ ] Proyecto Supabase creado
- [ ] Schema SQL ejecutado (7 tablas creadas)
- [ ] Variables de entorno configuradas (.env)
- [ ] Dependencias instaladas (supabase-py)
- [ ] Usuario admin creado y marcado como admin
- [ ] `auth.py` funciona (login/register)
- [ ] Al menos 2 CRUD completos (user, habito)
- [ ] Frontend actualizado para enviar tokens
- [ ] Tests básicos funcionan
- [ ] RLS políticas verificadas
- [ ] Documentación actualizada

---

## 🤝 Soporte

Si encuentras problemas durante la migración:

1. Revisa los logs del backend con uvicorn --reload
2. Revisa la consola de Supabase Dashboard > Logs
3. Verifica políticas RLS en Supabase Dashboard > Authentication > Policies
4. Consulta la documentación de supabase-py

**¡Buena suerte con la migración! 🚀**
