-- ============================================
-- HABITTRACK - SCHEMA CORREGIDO SIN RECURSIÓN
-- ============================================
-- Ejecutar en: Supabase Dashboard > SQL Editor
-- Este script crea todas las tablas, RLS y triggers

-- ============================================
-- 1. ELIMINAR TABLAS EXISTENTES (si hay problemas)
-- ============================================
-- Descomenta estas líneas si necesitas empezar desde cero
-- DROP POLICY IF EXISTS "users_select_policy" ON public.users;
-- DROP POLICY IF EXISTS "users_insert_policy" ON public.users;
-- DROP POLICY IF EXISTS "users_update_policy" ON public.users;
-- DROP TABLE IF EXISTS public.user_logro CASCADE;
-- DROP TABLE IF EXISTS public.logro CASCADE;
-- DROP TABLE IF EXISTS public.recordatorio CASCADE;
-- DROP TABLE IF EXISTS public.racha CASCADE;
-- DROP TABLE IF EXISTS public.registro_diario CASCADE;
-- DROP TABLE IF EXISTS public.habito CASCADE;
-- DROP TABLE IF EXISTS public.users CASCADE;

-- ============================================
-- 2. TABLA: users (sin recursión en RLS)
-- ============================================
CREATE TABLE IF NOT EXISTS public.users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    fecha_registro TIMESTAMPTZ DEFAULT NOW(),
    activo BOOLEAN DEFAULT TRUE,
    -- Onboarding fields
    onboarding_completado BOOLEAN DEFAULT FALSE,
    hora_dormir TIME NULL,
    hora_levantar TIME NULL,
    objetivos TEXT[] DEFAULT ARRAY[]::TEXT[],
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- RLS CORREGIDO PARA USERS (SIN RECURSIÓN)
-- ============================================
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;

-- Política 1: Permitir SELECT solo del propio usuario
-- CORRECCIÓN: Usa auth.uid() directamente, sin consultar la tabla users
DROP POLICY IF EXISTS "users_select_policy" ON public.users;
CREATE POLICY "users_select_policy" ON public.users
    FOR SELECT
    USING (id = auth.uid());

-- Política 2: Permitir INSERT durante registro (cualquiera puede registrarse)
DROP POLICY IF EXISTS "users_insert_policy" ON public.users;
CREATE POLICY "users_insert_policy" ON public.users
    FOR INSERT
    WITH CHECK (true); -- Permitir registro público

-- Política 3: Permitir UPDATE solo del propio usuario
DROP POLICY IF EXISTS "users_update_policy" ON public.users;
CREATE POLICY "users_update_policy" ON public.users
    FOR UPDATE
    USING (id = auth.uid())
    WITH CHECK (id = auth.uid());

-- ============================================
-- 3. TABLA: habito
-- ============================================
CREATE TABLE IF NOT EXISTS public.habito (
    id SERIAL PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    frecuencia VARCHAR(20) DEFAULT 'diario' CHECK (frecuencia IN ('diario', 'semanal', 'mensual')),
    objetivo_dias INT DEFAULT 30,
    color VARCHAR(7) DEFAULT '#3B82F6',
    icono VARCHAR(50) DEFAULT '⭐',
    activo BOOLEAN DEFAULT TRUE,
    fecha_inicio DATE DEFAULT CURRENT_DATE,
    fecha_fin DATE,
    dias_repeticion TEXT[] DEFAULT ARRAY['L','M','X','J','V','S','D'],
    momento_dia VARCHAR(20) DEFAULT 'cualquier' CHECK (momento_dia IN ('cualquier', 'manana', 'tarde', 'noche')),
    recordatorio_activo BOOLEAN DEFAULT FALSE,
    objetivo_duracion VARCHAR(50),
    objetivo_repeticiones INT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS para habito
ALTER TABLE public.habito ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "habito_select_policy" ON public.habito;
CREATE POLICY "habito_select_policy" ON public.habito
    FOR SELECT
    USING (user_id = auth.uid());

DROP POLICY IF EXISTS "habito_insert_policy" ON public.habito;
CREATE POLICY "habito_insert_policy" ON public.habito
    FOR INSERT
    WITH CHECK (user_id = auth.uid());

DROP POLICY IF EXISTS "habito_update_policy" ON public.habito;
CREATE POLICY "habito_update_policy" ON public.habito
    FOR UPDATE
    USING (user_id = auth.uid())
    WITH CHECK (user_id = auth.uid());

DROP POLICY IF EXISTS "habito_delete_policy" ON public.habito;
CREATE POLICY "habito_delete_policy" ON public.habito
    FOR DELETE
    USING (user_id = auth.uid());

-- ============================================
-- 4. TABLA: registro_diario
-- ============================================
CREATE TABLE IF NOT EXISTS public.registro_diario (
    id SERIAL PRIMARY KEY,
    habito_id INT NOT NULL REFERENCES public.habito(id) ON DELETE CASCADE,
    fecha DATE NOT NULL DEFAULT CURRENT_DATE,
    completado BOOLEAN DEFAULT FALSE,
    notas TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(habito_id, fecha)
);

-- RLS para registro_diario (verifica a través de habito)
ALTER TABLE public.registro_diario ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "registro_diario_select_policy" ON public.registro_diario;
CREATE POLICY "registro_diario_select_policy" ON public.registro_diario
    FOR SELECT
    USING (
        EXISTS (
            SELECT 1 FROM public.habito h
            WHERE h.id = registro_diario.habito_id
            AND h.user_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "registro_diario_insert_policy" ON public.registro_diario;
CREATE POLICY "registro_diario_insert_policy" ON public.registro_diario
    FOR INSERT
    WITH CHECK (
        EXISTS (
            SELECT 1 FROM public.habito h
            WHERE h.id = registro_diario.habito_id
            AND h.user_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "registro_diario_update_policy" ON public.registro_diario;
CREATE POLICY "registro_diario_update_policy" ON public.registro_diario
    FOR UPDATE
    USING (
        EXISTS (
            SELECT 1 FROM public.habito h
            WHERE h.id = registro_diario.habito_id
            AND h.user_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "registro_diario_delete_policy" ON public.registro_diario;
CREATE POLICY "registro_diario_delete_policy" ON public.registro_diario
    FOR DELETE
    USING (
        EXISTS (
            SELECT 1 FROM public.habito h
            WHERE h.id = registro_diario.habito_id
            AND h.user_id = auth.uid()
        )
    );

-- ============================================
-- 5. TABLA: racha
-- ============================================
CREATE TABLE IF NOT EXISTS public.racha (
    id SERIAL PRIMARY KEY,
    habito_id INT NOT NULL REFERENCES public.habito(id) ON DELETE CASCADE,
    dias_consecutivos INT DEFAULT 0,
    fecha_inicio DATE,
    fecha_fin DATE,
    activa BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(habito_id)
);

-- RLS para racha
ALTER TABLE public.racha ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "racha_select_policy" ON public.racha;
CREATE POLICY "racha_select_policy" ON public.racha
    FOR SELECT
    USING (
        EXISTS (
            SELECT 1 FROM public.habito h
            WHERE h.id = racha.habito_id
            AND h.user_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "racha_insert_policy" ON public.racha;
CREATE POLICY "racha_insert_policy" ON public.racha
    FOR INSERT
    WITH CHECK (
        EXISTS (
            SELECT 1 FROM public.habito h
            WHERE h.id = racha.habito_id
            AND h.user_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "racha_update_policy" ON public.racha;
CREATE POLICY "racha_update_policy" ON public.racha
    FOR UPDATE
    USING (
        EXISTS (
            SELECT 1 FROM public.habito h
            WHERE h.id = racha.habito_id
            AND h.user_id = auth.uid()
        )
    );

-- ============================================
-- 6. TABLA: recordatorio
-- ============================================
CREATE TABLE IF NOT EXISTS public.recordatorio (
    id SERIAL PRIMARY KEY,
    habito_id INT NOT NULL REFERENCES public.habito(id) ON DELETE CASCADE,
    hora TIME NOT NULL,
    dias_semana VARCHAR(20)[] DEFAULT ARRAY['L','M','X','J','V','S','D'],
    activo BOOLEAN DEFAULT TRUE,
    mensaje TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS para recordatorio
ALTER TABLE public.recordatorio ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "recordatorio_select_policy" ON public.recordatorio;
CREATE POLICY "recordatorio_select_policy" ON public.recordatorio
    FOR SELECT
    USING (
        EXISTS (
            SELECT 1 FROM public.habito h
            WHERE h.id = recordatorio.habito_id
            AND h.user_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "recordatorio_insert_policy" ON public.recordatorio;
CREATE POLICY "recordatorio_insert_policy" ON public.recordatorio
    FOR INSERT
    WITH CHECK (
        EXISTS (
            SELECT 1 FROM public.habito h
            WHERE h.id = recordatorio.habito_id
            AND h.user_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "recordatorio_update_policy" ON public.recordatorio;
CREATE POLICY "recordatorio_update_policy" ON public.recordatorio
    FOR UPDATE
    USING (
        EXISTS (
            SELECT 1 FROM public.habito h
            WHERE h.id = recordatorio.habito_id
            AND h.user_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "recordatorio_delete_policy" ON public.recordatorio;
CREATE POLICY "recordatorio_delete_policy" ON public.recordatorio
    FOR DELETE
    USING (
        EXISTS (
            SELECT 1 FROM public.habito h
            WHERE h.id = recordatorio.habito_id
            AND h.user_id = auth.uid()
        )
    );

-- ============================================
-- 7. TABLA: logro
-- ============================================
CREATE TABLE IF NOT EXISTS public.logro (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    icono VARCHAR(50) DEFAULT '🏆',
    tipo VARCHAR(20) DEFAULT 'racha' CHECK (tipo IN ('racha', 'total', 'especial')),
    criterio_valor INT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS para logro (público, solo lectura)
ALTER TABLE public.logro ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "logro_select_policy" ON public.logro;
CREATE POLICY "logro_select_policy" ON public.logro
    FOR SELECT
    USING (true); -- Todos pueden ver logros

-- ============================================
-- 8. TABLA: user_logro
-- ============================================
CREATE TABLE IF NOT EXISTS public.user_logro (
    id SERIAL PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    logro_id INT NOT NULL REFERENCES public.logro(id) ON DELETE CASCADE,
    fecha_obtencion TIMESTAMPTZ DEFAULT NOW(),
    habito_id INT REFERENCES public.habito(id) ON DELETE SET NULL,
    UNIQUE(user_id, logro_id)
);

-- RLS para user_logro
ALTER TABLE public.user_logro ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "user_logro_select_policy" ON public.user_logro;
CREATE POLICY "user_logro_select_policy" ON public.user_logro
    FOR SELECT
    USING (user_id = auth.uid());

DROP POLICY IF EXISTS "user_logro_insert_policy" ON public.user_logro;
CREATE POLICY "user_logro_insert_policy" ON public.user_logro
    FOR INSERT
    WITH CHECK (user_id = auth.uid());

-- ============================================
-- 9. TRIGGERS para updated_at
-- ============================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS update_users_updated_at ON public.users;
CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON public.users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_habito_updated_at ON public.habito;
CREATE TRIGGER update_habito_updated_at
    BEFORE UPDATE ON public.habito
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_racha_updated_at ON public.racha;
CREATE TRIGGER update_racha_updated_at
    BEFORE UPDATE ON public.racha
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- 10. ÍNDICES para mejorar rendimiento
-- ============================================
CREATE INDEX IF NOT EXISTS idx_habito_user_id ON public.habito(user_id);
CREATE INDEX IF NOT EXISTS idx_registro_diario_habito_id ON public.registro_diario(habito_id);
CREATE INDEX IF NOT EXISTS idx_registro_diario_fecha ON public.registro_diario(fecha);
CREATE INDEX IF NOT EXISTS idx_racha_habito_id ON public.racha(habito_id);
CREATE INDEX IF NOT EXISTS idx_recordatorio_habito_id ON public.recordatorio(habito_id);
CREATE INDEX IF NOT EXISTS idx_user_logro_user_id ON public.user_logro(user_id);
CREATE INDEX IF NOT EXISTS idx_user_logro_logro_id ON public.user_logro(logro_id);

-- ============================================
-- 11. DATOS INICIALES: Logros predefinidos
-- ============================================
INSERT INTO public.logro (nombre, descripcion, icono, tipo, criterio_valor) VALUES
('Primera Racha', 'Completaste tu primer hábito', '🌟', 'racha', 1),
('Semana Completa', 'Mantuviste un hábito por 7 días', '🔥', 'racha', 7),
('Mes de Constancia', 'Mantuviste un hábito por 30 días', '💪', 'racha', 30),
('Imparable', 'Racha de 100 días en un hábito', '🏆', 'racha', 100),
('Principiante', 'Completaste 10 días en total', '🎯', 'total', 10),
('Dedicado', 'Completaste 50 días en total', '⭐', 'total', 50),
('Maestro', 'Completaste 365 días en total', '👑', 'total', 365)
ON CONFLICT DO NOTHING;

-- ============================================
-- ✅ SCRIPT COMPLETADO
-- ============================================
-- Todas las tablas, políticas RLS, triggers e índices han sido creados
-- Ahora puedes usar la API de FastAPI con Supabase