# Migraciones de Base de Datos

## Cómo aplicar las migraciones en Supabase

### Opción 1: Usando el Dashboard de Supabase (Recomendado)

1. Ve a tu proyecto en Supabase Dashboard
2. Navega a **SQL Editor**
3. Crea una nueva query
4. Copia y pega el contenido de `migrations/add_habito_fields.sql`
5. Haz clic en **Run** para ejecutar la migración

### Opción 2: Usando CLI de Supabase (si está configurado)

```bash
supabase migration create add_habito_fields
# Copia el contenido de migrations/add_habito_fields.sql al archivo generado
supabase db push
```

## Migraciones Disponibles

### `add_habito_fields.sql`
**Fecha:** 2024  
**Descripción:** Agrega campos adicionales a la tabla `habito` para mejorar la funcionalidad:

- `dias_repeticion` (TEXT[]): Array con los días de la semana (L,M,X,J,V,S,D)
- `momento_dia` (VARCHAR): Momento preferido del día ('cualquier', 'manana', 'tarde', 'noche')
- `recordatorio_activo` (BOOLEAN): Indicador de recordatorios activos
- `objetivo_duracion` (VARCHAR): Duración objetivo (ej: "30 min")
- `objetivo_repeticiones` (INT): Número de repeticiones objetivo

**Cambios en la aplicación:**
- Frontend: EditarHabito.jsx ahora tiene la misma interfaz que CrearHabito.jsx
- Backend: Schemas actualizados para soportar los nuevos campos
- La migración es **backward compatible** - todos los campos tienen valores por defecto

## Verificar que la migración se aplicó correctamente

Ejecuta esta query en el SQL Editor:

```sql
SELECT column_name, data_type, column_default 
FROM information_schema.columns 
WHERE table_name = 'habito' 
ORDER BY ordinal_position;
```

Deberías ver las nuevas columnas: `dias_repeticion`, `momento_dia`, `recordatorio_activo`, `objetivo_duracion`, `objetivo_repeticiones`.

## Rollback (si es necesario)

Si necesitas revertir la migración:

```sql
ALTER TABLE public.habito DROP COLUMN IF EXISTS dias_repeticion;
ALTER TABLE public.habito DROP COLUMN IF EXISTS momento_dia;
ALTER TABLE public.habito DROP COLUMN IF EXISTS recordatorio_activo;
ALTER TABLE public.habito DROP COLUMN IF EXISTS objetivo_duracion;
ALTER TABLE public.habito DROP COLUMN IF EXISTS objetivo_repeticiones;
```

## Notas Importantes

- ⚠️ Ejecuta siempre las migraciones en un ambiente de desarrollo/staging primero
- ✅ Todos los valores por defecto están configurados para no romper funcionalidad existente
- ✅ Los triggers de `updated_at` se mantienen funcionando
- ✅ Las políticas RLS no se ven afectadas
