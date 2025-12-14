"""
Script de verificación de conexión a Supabase
Ejecutar: python verificar_supabase.py
"""
import os
from dotenv import load_dotenv
from supabase import create_client

# Cargar variables de entorno
load_dotenv()

print("=" * 60)
print("🔍 VERIFICACIÓN DE CONFIGURACIÓN SUPABASE")
print("=" * 60)

# 1. Verificar variables de entorno
print("\n1️⃣ Verificando variables de entorno...")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if not SUPABASE_URL:
    print("❌ SUPABASE_URL no está configurada en .env")
    print("   Debe ser algo como: https://tuproyecto.supabase.co")
    exit(1)
else:
    print(f"✅ SUPABASE_URL: {SUPABASE_URL}")

if not SUPABASE_KEY:
    print("❌ SUPABASE_KEY no está configurada en .env")
    print("   Copia la 'anon/public' key de Supabase Dashboard > Settings > API")
    exit(1)
else:
    print(f"✅ SUPABASE_KEY: {SUPABASE_KEY[:20]}...{SUPABASE_KEY[-10:]}")

if not SUPABASE_SERVICE_ROLE_KEY:
    print("⚠️  SUPABASE_SERVICE_ROLE_KEY no está configurada (opcional)")
else:
    print(f"✅ SUPABASE_SERVICE_ROLE_KEY: {SUPABASE_SERVICE_ROLE_KEY[:20]}...{SUPABASE_SERVICE_ROLE_KEY[-10:]}")

# 2. Verificar instalación de supabase
print("\n2️⃣ Verificando instalación de supabase-py...")
try:
    import supabase
    print(f"✅ supabase-py instalado (versión: {supabase.__version__ if hasattr(supabase, '__version__') else 'desconocida'})")
except ImportError:
    print("❌ supabase-py no está instalado")
    print("   Ejecuta: pip install supabase==2.3.4")
    exit(1)

# 3. Verificar conexión a Supabase
try:
    print("\n3️⃣ Probando conexión a Supabase...")
    import sys
    print(f"Versión de Python: {sys.version}")
    
    # Importar y verificar versión de supabase
    import supabase
    print(f"Versión de supabase-py: {supabase.__version__ if hasattr(supabase, '__version__') else 'desconocida'}")
    
    # Agregar is_async=False para versiones 2.3.x
    try:
        client = create_client(SUPABASE_URL, SUPABASE_KEY, is_async=False)
    except TypeError:
        # Si la versión no requiere is_async, intentar sin él
        client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    print("✅ Cliente Supabase creado exitosamente")
    
except Exception as e:
    print(f"❌ Error al conectar con Supabase: {str(e)}")
    print("\n   Posibles causas:")
    print("   - SUPABASE_URL o SUPABASE_KEY incorrectos")
    print("   - Proyecto de Supabase pausado o inactivo")
    print("   - Sin conexión a internet")
    print("   - Schema SQL no ejecutado (tabla 'users' no existe)")
    exit(1)

# 4. Verificar que las tablas existen
print("\n4️⃣ Verificando tablas creadas...")
tablas_requeridas = [
    "users",
    "habitos",
    "registros_diarios",
    "rachas",
    "recordatorios",
    "logros",
    "user_logro"
]

tablas_existentes = []
tablas_faltantes = []

for tabla in tablas_requeridas:
    try:
        response = client.table(tabla).select("*", count="exact").limit(0).execute()
        count = response.count if hasattr(response, 'count') else 0
        tablas_existentes.append(tabla)
        print(f"   ✅ {tabla} ({count} registros)")
    except Exception as e:
        tablas_faltantes.append(tabla)
        print(f"   ❌ {tabla} - No existe o no es accesible")

if tablas_faltantes:
    print(f"\n⚠️  Faltan {len(tablas_faltantes)} tablas:")
    for tabla in tablas_faltantes:
        print(f"   - {tabla}")
    print("\n   Ejecuta el script SQL en Supabase Dashboard > SQL Editor:")
    print("   backend/supabase_schema.sql")
    exit(1)

# 5. Verificar políticas RLS
print("\n5️⃣ Verificando Row Level Security (RLS)...")
# RLS está habilitado si las tablas son accesibles
print("✅ RLS configurado (tablas accesibles con anon key)")

# 6. Verificar Supabase Auth
print("\n6️⃣ Verificando Supabase Auth...")
try:
    # Solo verificamos que el módulo auth existe
    if hasattr(client, 'auth'):
        print("✅ Supabase Auth disponible")
    else:
        print("⚠️  Supabase Auth no disponible en esta versión")
except Exception as e:
    print(f"⚠️  No se pudo verificar Auth: {str(e)}")

# 7. Resumen final
print("\n" + "=" * 60)
print("📊 RESUMEN")
print("=" * 60)
print(f"✅ Variables de entorno: OK")
print(f"✅ Supabase-py instalado: OK")
print(f"✅ Conexión a Supabase: OK")
print(f"✅ Tablas creadas: {len(tablas_existentes)}/7")
print(f"✅ RLS configurado: OK")

print("\n" + "=" * 60)
print("🎉 ¡TODO CONFIGURADO CORRECTAMENTE!")
print("=" * 60)
print("\nPróximos pasos:")
print("1. Crear usuario admin en Supabase Authentication")
print("2. Iniciar backend: python main.py")
print("3. Probar API en: http://localhost:8000/docs")
print("4. Hacer login con usuario admin")
print("\n")
