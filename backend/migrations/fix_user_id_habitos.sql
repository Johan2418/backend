-- ============================================
-- SCRIPT DE CORRECCIÓN: Arreglar user_id en hábitos
-- ============================================
-- Este script corrige el problema donde los hábitos no aparecen
-- porque el user_id no coincide con el del token JWT

-- PASO 1: Ver el problema
-- Ejecuta esto primero para entender qué está pasando

-- Ver los usuarios que existen
SELECT id, email, onboarding_completado FROM public.users LIMIT 5;

-- Ver los hábitos y sus user_id
SELECT id, nombre, user_id, created_at FROM public.habito LIMIT 5;

-- Contar hábitos sin usuario válido
SELECT COUNT(*) as habitos_huerfanos
FROM public.habito h
WHERE NOT EXISTS (
    SELECT 1 FROM public.users u WHERE u.id = h.user_id
);

-- ============================================
-- PASO 2: Identificar el usuario correcto
-- ============================================
-- Ejecuta esto para ver tu usuario actual
-- Reemplaza 'tu-email@example.com' con tu email real

SELECT id, email FROM public.users WHERE email = 'tu-email@example.com';

-- ============================================
-- PASO 3: Actualizar hábitos huérfanos
-- ============================================
-- ⚠️ CUIDADO: Esto asignará TODOS los hábitos huérfanos a UN usuario
-- Solo ejecuta si estás seguro

-- Opción A: Si hay UN SOLO usuario en el sistema
UPDATE public.habito
SET user_id = (SELECT id FROM public.users LIMIT 1)
WHERE NOT EXISTS (
    SELECT 1 FROM public.users u WHERE u.id = habito.user_id
);

-- Opción B: Si conoces el UUID del usuario correcto
-- Reemplaza 'USUARIO-UUID-AQUI' con el UUID real
/*
UPDATE public.habito
SET user_id = 'USUARIO-UUID-AQUI'::UUID
WHERE NOT EXISTS (
    SELECT 1 FROM public.users u WHERE u.id = habito.user_id
);
*/

-- ============================================
-- PASO 4: Verificar la corrección
-- ============================================
-- Todos los hábitos deben tener un user_id válido ahora

SELECT 
    h.id,
    h.nombre,
    h.user_id,
    u.email as usuario_email,
    CASE 
        WHEN u.id IS NULL THEN '❌ Sin usuario'
        ELSE '✅ OK'
    END as estado
FROM public.habito h
LEFT JOIN public.users u ON h.user_id = u.id
ORDER BY h.created_at DESC;

-- Contar hábitos por usuario
SELECT 
    u.email,
    COUNT(h.id) as total_habitos
FROM public.users u
LEFT JOIN public.habito h ON h.user_id = u.id
GROUP BY u.email;

-- ============================================
-- SOLUCIÓN ALTERNATIVA: Eliminar y recrear
-- ============================================
-- Si los hábitos son de prueba y prefieres empezar de cero:
/*
-- ⚠️ PELIGRO: Esto BORRARÁ todos los hábitos y datos relacionados
TRUNCATE TABLE public.registro_diario CASCADE;
TRUNCATE TABLE public.racha CASCADE;
TRUNCATE TABLE public.habito CASCADE;

-- Después de esto, ve al onboarding para crear nuevos hábitos
*/
