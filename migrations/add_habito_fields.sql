-- Migración: Agregar campos adicionales a la tabla habito
-- Fecha: 2024
-- Descripción: Añade campos para días de repetición, momento del día, recordatorios y objetivos detallados

-- Agregar columna para días de repetición (array de strings)
ALTER TABLE public.habito 
ADD COLUMN IF NOT EXISTS dias_repeticion TEXT[] DEFAULT ARRAY['L','M','X','J','V','S','D'];

-- Agregar columna para momento del día
ALTER TABLE public.habito 
ADD COLUMN IF NOT EXISTS momento_dia VARCHAR(20) DEFAULT 'cualquier' 
CHECK (momento_dia IN ('cualquier', 'manana', 'tarde', 'noche'));

-- Agregar columna para recordatorio activo
ALTER TABLE public.habito 
ADD COLUMN IF NOT EXISTS recordatorio_activo BOOLEAN DEFAULT FALSE;

-- Agregar columna para duración del objetivo (ej: "30 min", "1 hora")
ALTER TABLE public.habito 
ADD COLUMN IF NOT EXISTS objetivo_duracion VARCHAR(50);

-- Agregar columna para número de repeticiones del objetivo
ALTER TABLE public.habito 
ADD COLUMN IF NOT EXISTS objetivo_repeticiones INT;

-- Comentarios para documentación
COMMENT ON COLUMN public.habito.dias_repeticion IS 'Array con los días de la semana en que se repite el hábito (L,M,X,J,V,S,D)';
COMMENT ON COLUMN public.habito.momento_dia IS 'Momento preferido del día para realizar el hábito';
COMMENT ON COLUMN public.habito.recordatorio_activo IS 'Indica si el usuario tiene recordatorios activos para este hábito';
COMMENT ON COLUMN public.habito.objetivo_duracion IS 'Duración objetivo del hábito (ej: 30 min, 1 hora)';
COMMENT ON COLUMN public.habito.objetivo_repeticiones IS 'Número de repeticiones objetivo del hábito';

-- Actualizar el trigger de updated_at si no existe
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS update_habito_updated_at ON public.habito;
CREATE TRIGGER update_habito_updated_at
    BEFORE UPDATE ON public.habito
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
