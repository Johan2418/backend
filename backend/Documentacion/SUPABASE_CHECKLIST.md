# 📋 Lista de Tareas: Configuración de Supabase

## ✅ Qué Debes Crear en Supabase

### 1️⃣ Crear Proyecto Nuevo
- [ ] Ir a [supabase.com](https://supabase.com)
- [ ] Hacer clic en "New Project"
- [ ] Completar:
  - **Organization**: Crear o seleccionar una
  - **Name**: `HabitTrack` (o el nombre que prefieras)
  - **Database Password**: Crear contraseña segura (guárdala)
  - **Region**: Seleccionar región más cercana
  - **Pricing Plan**: Free (suficiente para desarrollo)
- [ ] Hacer clic en "Create new project"
- [ ] Esperar 2-3 minutos mientras se crea

---

### 2️⃣ Ejecutar Script SQL (Schema)
- [ ] Ir a **SQL Editor** en el menú lateral
- [ ] Hacer clic en "+ New query"
- [ ] Copiar TODO el contenido de `backend/supabase_schema.sql`
- [ ] Pegar en el editor SQL
- [ ] Hacer clic en "Run" (botón ▶️)
- [ ] Verificar mensaje de éxito: "Schema creation completed successfully!"

---

### 3️⃣ Verificar Tablas Creadas
- [ ] Ir a **Table Editor** en el menú lateral
- [ ] Confirmar que existen estas 7 tablas:

| Tabla | Descripción |
|-------|-------------|
| **users** | Usuarios del sistema |
| **habitos** | Hábitos de usuarios |
| **registros_diarios** | Logs diarios de hábitos |
| **rachas** | Rachas consecutivas |
| **recordatorios** | Recordatorios de hábitos |
| **logros** | Achievements disponibles |
| **user_logro** | Logros obtenidos por usuarios |

---

### 4️⃣ Obtener Credenciales de API
- [ ] Ir a **Settings** (⚙️) > **API**
- [ ] Copiar estas credenciales:

#### Project URL
```
https://tuproyecto.supabase.co
```
☝️ **Variable**: `SUPABASE_URL`

#### anon public (API Key)
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```
☝️ **Variable**: `SUPABASE_KEY`

#### service_role (Secret Key)
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```
☝️ **Variable**: `SUPABASE_SERVICE_ROLE_KEY`
⚠️ **NUNCA expongas esta clave públicamente**

---

### 5️⃣ Verificar Políticas RLS
- [ ] Ir a **Authentication** > **Policies**
- [ ] Confirmar que hay políticas para cada tabla:
  - users (3 políticas)
  - habitos (4 políticas)
  - registros_diarios (4 políticas)
  - rachas (2 políticas)
  - recordatorios (2 políticas)
  - logros (2 políticas)
  - user_logro (2 políticas)

---

### 6️⃣ Crear Usuario Administrador
- [ ] Ir a **Authentication** > **Users**
- [ ] Hacer clic en **"Add user"** > **"Create new user"**
- [ ] Completar formulario:
  - **Email**: `admin@habittrack.com`
  - **Password**: Crear contraseña segura
  - **Auto Confirm User**: ✅ Activar
  - **User Metadata**: `{"nombre": "Administrador"}`
- [ ] Hacer clic en "Create user"
- [ ] Ir a **SQL Editor** y ejecutar:
```sql
UPDATE users 
SET es_admin = TRUE 
WHERE email = 'admin@habittrack.com';
```

---

### 7️⃣ Configurar Variables de Entorno (Backend)
- [ ] Crear archivo `.env` en `backend/` (copiar de `.env.example`)
- [ ] Pegar las credenciales obtenidas en paso 4:
```env
SUPABASE_URL=https://tuproyecto.supabase.co
SUPABASE_KEY=tu_anon_key_aqui
SUPABASE_SERVICE_ROLE_KEY=tu_service_role_key_aqui
```

---

### 8️⃣ (Opcional) Verificar Datos Iniciales
- [ ] Ir a **Table Editor** > **logros**
- [ ] Debería haber 6 logros creados por el script:
  - Primera Victoria
  - Racha de Fuego
  - Dedicado
  - Imparable
  - Coleccionista
  - Maestro de Hábitos

---

### 9️⃣ (Opcional) Configurar Storage
Si planeas subir imágenes (avatares, iconos):
- [ ] Ir a **Storage** en el menú lateral
- [ ] Crear un nuevo bucket: `avatars`
- [ ] Configurar políticas de acceso público si necesario

---

### 🔟 (Opcional) Habilitar Realtime
Si quieres notificaciones en tiempo real:
- [ ] Ir a **Database** > **Replication**
- [ ] Habilitar replication para tablas que necesites:
  - `habitos` (para ver cambios de otros usuarios si es colaborativo)
  - `registros_diarios` (para sincronización en tiempo real)

---

## 🧪 Verificación Final

### Probar Conexión desde Backend

```powershell
cd backend
python -c "from app.core.supabase_client import get_supabase_client; client = get_supabase_client(); print('✅ Conexión exitosa:', client.table('users').select('id').limit(0).execute())"
```

Si ves `✅ Conexión exitosa`, ¡todo está configurado correctamente!

---

## 📊 Resumen de lo Creado en Supabase

| Componente | Cantidad | Descripción |
|------------|----------|-------------|
| **Tablas** | 7 | users, habitos, registros_diarios, rachas, recordatorios, logros, user_logro |
| **Índices** | 15+ | Para optimizar queries |
| **Foreign Keys** | 6 | Para mantener integridad referencial |
| **Políticas RLS** | 19 | Para seguridad multi-tenant |
| **Triggers** | 4 | Para actualizar timestamps automáticamente |
| **Funciones** | 1 | update_updated_at_column() |
| **Logros** | 6 | Datos iniciales de ejemplo |
| **Usuario Admin** | 1 | admin@habittrack.com |

---

## 🎯 Próximos Pasos

Después de completar estas tareas:

1. ✅ Instalar dependencias: `pip install -r requirements.txt`
2. ✅ Iniciar backend: `python main.py` o `uvicorn main:app --reload`
3. ✅ Probar endpoints con Swagger: `http://localhost:8000/docs`
4. ✅ Probar login con usuario admin creado
5. ✅ Actualizar frontend para usar nuevos endpoints de auth

---

## ❓ ¿Necesitas Ayuda?

Si encuentras problemas:
- 📖 Consulta `MIGRACION_SUPABASE.md` para guía detallada
- 🔍 Revisa logs en Supabase Dashboard > Logs
- 🐛 Verifica configuración en `.env`
- 💬 Busca en [Supabase Discord](https://discord.supabase.com)
