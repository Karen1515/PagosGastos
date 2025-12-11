#!/bin/bash

# Script de inicialización para el contenedor Docker
echo "Iniciando aplicación PagosGastos..."

# Esperar a que la base de datos esté lista (si se usa PostgreSQL)
echo "Esperando a que la base de datos esté lista..."
sleep 2

# Aplicar migraciones
echo "Aplicando migraciones de base de datos..."
python manage.py migrate --noinput

# Crear superusuario si no existe
echo "Verificando usuario administrador..."
python manage.py shell << END
from django.contrib.auth.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('Superusuario creado: admin/admin123')
else:
    print('Superusuario ya existe')
END

# Verificar y crear grupos si no existen
echo "Verificando grupos de usuarios..."
python manage.py shell << END
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

# Crear grupos si no existen
empleado_group, created = Group.objects.get_or_create(name='Empleado')
if created:
    print('Grupo Empleado creado')

supervisor_group, created = Group.objects.get_or_create(name='Supervisor')
if created:
    print('Grupo Supervisor creado')

administrador_group, created = Group.objects.get_or_create(name='Administrador')
if created:
    print('Grupo Administrador creado')
END

# Verificar y crear categorías si no existen
echo "Verificando categorías..."
python manage.py shell << END
from gastos.models import Categoria

categorias = ['Nómina', 'Servicios', 'Compras', 'Mantenimiento']
for nombre in categorias:
    cat, created = Categoria.objects.get_or_create(
        nombre=nombre,
        defaults={'descripcion': f'Gastos de {nombre.lower()}', 'activo': True}
    )
    if created:
        print(f'Categoría creada: {nombre}')
END

# Verificar y crear cuentas bancarias si no existen
echo "Verificando cuentas bancarias..."
python manage.py shell << END
from gastos.models import CuentaBancaria
from decimal import Decimal

cuentas = [
    {
        'nombre': 'Cuenta Corriente Principal',
        'numero_cuenta': '0123456789',
        'banco': 'BBVA Bancomer',
        'balance': Decimal('50000.00')
    },
    {
        'nombre': 'Cuenta de Nómina',
        'numero_cuenta': '9876543210',
        'banco': 'Santander',
        'balance': Decimal('30000.00')
    }
]

for cuenta_data in cuentas:
    cuenta, created = CuentaBancaria.objects.get_or_create(
        numero_cuenta=cuenta_data['numero_cuenta'],
        defaults=cuenta_data
    )
    if created:
        print(f'Cuenta bancaria creada: {cuenta.banco} - {cuenta.nombre}')
END

# Verificar y crear usuarios de prueba si no existen
echo "Verificando usuarios de prueba..."
python manage.py shell << END
from django.contrib.auth.models import User, Group

usuarios = [
    {'username': 'empleado1', 'password': 'empleado123', 'group': 'Empleado'},
    {'username': 'supervisor1', 'password': 'supervisor123', 'group': 'Supervisor'},
    {'username': 'administrador1', 'password': 'admin123', 'group': 'Administrador'},
]

for user_data in usuarios:
    if not User.objects.filter(username=user_data['username']).exists():
        user = User.objects.create_user(
            username=user_data['username'],
            password=user_data['password'],
            email=f"{user_data['username']}@example.com"
        )
        group = Group.objects.get(name=user_data['group'])
        user.groups.add(group)
        print(f"Usuario creado: {user_data['username']} (Grupo: {user_data['group']})")
END

# Recolectar archivos estáticos
echo "Recolectando archivos estáticos..."
python manage.py collectstatic --noinput --clear

echo "Inicialización completada. Iniciando servidor..."

# Ejecutar el comando pasado al contenedor
exec "$@"
