# 💸 Sistema de Gestión de Gastos y Pagos

![Django](https://img.shields.io/badge/Django-6.0-092E20?logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white)
![Deploy](https://img.shields.io/badge/Deploy-Render-46E3B7?logo=render&logoColor=white)

Sistema web desarrollado en Django para gestionar gastos y pagos de una empresa, con flujo de aprobación, control de estados, gestión de cuentas bancarias y un dashboard con visualizaciones interactivas.

## 🚀 Demo en vivo

**👉 [pagosgastos.onrender.com](https://pagosgastos.onrender.com)**
<!-- Reemplaza el enlace de arriba por la URL real que te asigne Render tras el despliegue. -->

Puedes iniciar sesión con cualquiera de estos usuarios de prueba:

| Usuario       | Contraseña     | Rol         |
|---------------|----------------|-------------|
| `admin`       | `admin123`     | Superusuario / Administrador |
| `supervisor1` | `supervisor123`| Supervisor  |
| `empleado1`   | `empleado123`  | Empleado    |

> ℹ️ La demo está en el plan gratuito de Render: tras unos minutos de inactividad se "duerme", por lo que **la primera visita puede tardar ~30-50 segundos** en despertar. Los datos de ejemplo se recargan en cada despliegue.

## Características Principales

- **Gestión de Gastos**: Crear, aprobar y dar seguimiento a gastos con diferentes estados
- **Generación de Pagos**: Generar pagos automáticamente desde gastos aprobados
- **Flujo de Aprobación**: Estados: Creado → Aprobado → Pago Generado → Pagado (+ Cancelado)
- **Control de Cuentas Bancarias**: Gestión de balance de cuentas con actualización automática
- **Dashboard con Gráficos**: Visualización de estadísticas con Chart.js
- **Sistema de Roles**: Empleado, Supervisor y Administrador con permisos específicos
- **Auditoría**: Historial completo de cambios en cada gasto
- **Categorías**: Clasificación de gastos por tipo

## Tecnologías Utilizadas

- **Backend**: Django 6.0
- **Frontend**: Bootstrap 5 + Chart.js
- **Base de Datos**: SQLite
- **Servidor de producción**: Gunicorn + WhiteNoise
- **Contenedores**: Docker + Docker Compose
- **Despliegue**: Render
- **Python**: 3.13

## Instalación

### Opción 1: Instalación con Docker (Recomendado)

La forma más rápida y sencilla de ejecutar el proyecto es usando Docker. Esta opción automatiza completamente la configuración del entorno, la creación de la base de datos y los datos iniciales.

#### Prerequisitos

- Docker
- Docker Compose

#### Pasos

1. **Clonar o navegar al directorio del proyecto**
   ```bash
   cd PagosGastos
   ```

2. **Construir y ejecutar el contenedor**
   ```bash
   docker-compose up --build
   ```

   El script automáticamente:
   - Instalará todas las dependencias
   - Aplicará las migraciones de base de datos
   - Creará el superusuario (admin/admin123)
   - Creará los grupos de usuarios (Empleado, Supervisor, Administrador)
   - Creará las categorías iniciales (Nómina, Servicios, Compras, Mantenimiento)
   - Creará las cuentas bancarias de prueba
   - Creará los usuarios de prueba
   - Recolectará los archivos estáticos
   - Iniciará el servidor en http://localhost:8010

3. **Acceder a la aplicación**
   - Aplicación principal: http://localhost:8010/
   - Panel de administración: http://localhost:8010/admin/

4. **Detener el contenedor**
   ```bash
   docker-compose down
   ```

5. **Comandos útiles de Docker**
   ```bash
   # Ver logs del contenedor
   docker-compose logs -f

   # Ejecutar comandos dentro del contenedor
   docker-compose exec web python manage.py shell

   # Reiniciar el contenedor
   docker-compose restart

   # Eliminar contenedores y volúmenes (resetear todo)
   docker-compose down -v
   ```

### Opción 2: Instalación Manual (Sin Docker)

#### Prerequisitos

- Python 3.8 o superior
- pip

#### Pasos

1. **Clonar o navegar al directorio del proyecto**
   ```bash
   cd PagosGastos
   ```

2. **Crear y activar entorno virtual (recomendado)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Linux/Mac
   # venv\Scripts\activate  # En Windows
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   # O manualmente:
   # pip install django pillow
   ```

4. **El proyecto ya tiene las migraciones aplicadas y datos de prueba**
   - Si necesitas resetear la base de datos:
   ```bash
   rm db.sqlite3
   python manage.py migrate
   python manage.py createsuperuser
   ```

### Opción 3: Despliegue en producción (Render)

El proyecto incluye un blueprint `render.yaml` para desplegar la demo en vivo en [Render](https://render.com) con un par de clics:

1. Sube el repositorio a GitHub (si aún no lo has hecho).
2. En Render: **New → Blueprint** y conecta este repositorio.
3. Render detecta `render.yaml` automáticamente; pulsa **Apply**.
4. Render construye la imagen Docker, genera una `SECRET_KEY` segura, aplica migraciones, carga los datos de ejemplo y publica la app en una URL `https://<tu-app>.onrender.com`.

La configuración de producción usa **Gunicorn** como servidor WSGI y **WhiteNoise** para servir los archivos estáticos. Los ajustes sensibles se controlan por variables de entorno (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`); el dominio público de Render se detecta automáticamente para `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS`.

## Usuarios de Prueba

El sistema incluye los siguientes usuarios de prueba:

| Usuario        | Contraseña     | Rol            | Permisos                                          |
|----------------|----------------|----------------|---------------------------------------------------|
| admin          | admin123       | Superusuario   | Acceso completo al sistema                        |
| empleado1      | empleado123    | Empleado       | Crear gastos, ver sus propios gastos              |
| supervisor1    | supervisor123  | Supervisor     | Aprobar gastos, generar pagos, ver todos los gastos |
| administrador1 | admin123       | Administrador  | Acceso completo + gestión de cuentas y categorías |

## Ejecutar el Proyecto

```bash
python manage.py runserver
```

Accede a:
- **Aplicación principal**: http://localhost:8000/
- **Panel de administración**: http://localhost:8000/admin/

## Estructura del Proyecto

```
PagosGastos/
├── PagosGastos/          # Configuración del proyecto
│   ├── settings.py       # Configuración general
│   └── urls.py           # URLs principales
├── gastos/               # Aplicación principal
│   ├── models.py         # Modelos de datos
│   ├── views.py          # Vistas
│   ├── forms.py          # Formularios
│   ├── urls.py           # Rutas de la app
│   ├── admin.py          # Configuración del admin
│   ├── signals.py        # Signals para auditoría
│   ├── decorators.py     # Decoradores de permisos
│   ├── templates/        # Templates HTML
│   └── static/           # Archivos estáticos
├── db.sqlite3            # Base de datos
├── manage.py             # Script de Django
├── Dockerfile            # Definición de imagen Docker
├── docker-compose.yml    # Configuración de servicios Docker
├── entrypoint.sh         # Script de inicialización
├── requirements.txt      # Dependencias de Python
└── .dockerignore         # Archivos excluidos de Docker
```

### Archivos de Docker

- **Dockerfile**: Define la imagen del contenedor con Python 3.13, instala dependencias y configura el entorno
- **docker-compose.yml**: Orquesta los servicios y configura volúmenes para persistencia de datos
- **entrypoint.sh**: Script que se ejecuta al iniciar el contenedor, automatiza:
  - Aplicación de migraciones
  - Creación de superusuario
  - Creación de grupos de permisos
  - Carga de datos iniciales (categorías, cuentas bancarias, usuarios de prueba)
  - Recolección de archivos estáticos
- **.dockerignore**: Excluye archivos innecesarios del contenedor para optimizar el tamaño de la imagen

## Modelos de Datos

### Diagrama de Base de Datos

![diagrama de base de datos](diagrama.png)

### Descripción de Modelos

### Categoria
- Clasificación de gastos (Nómina, Servicios, Compras, etc.)

### CuentaBancaria
- Gestión de cuentas con balance automático
- Se descuenta el balance al marcar un pago como pagado

### Gasto
- Folio auto-generado (GAS-2024-0001)
- Estados: CREADO, APROBADO, PAGO_GENERADO, PAGADO, CANCELADO
- Relación con categoría y usuario creador
- Métodos: aprobar(), generar_pago(), cancelar()

### Pago
- Folio auto-generado (PAG-2024-0001)
- Relación one-to-one con Gasto
- Actualiza balance de cuenta al marcar como pagado

### HistorialCambio
- Auditoría automática de todos los cambios en gastos

## Flujo de Trabajo

### Diagrama de Flujo del Proceso

![Diagrama de flujo del proceso](diagrama-de-flujo.png)

### Flujo Normal

1. **Empleado** crea un gasto → Estado: CREADO
2. **Supervisor** revisa y aprueba → Estado: APROBADO
3. **Supervisor/Admin** genera pago seleccionando cuenta bancaria → Estado: PAGO_GENERADO
4. **Admin** marca pago como realizado con referencia → Estado: PAGADO
   - Se descuenta automáticamente el monto del balance de la cuenta

### Flujo de Cancelación

- Gastos en estado CREADO: Puede cancelar el creador
- Gastos APROBADOS: Solo supervisores/administradores
- Gastos PAGADOS: No se pueden cancelar

## Características del Dashboard

- **Cards de estadísticas**: Contadores por estado de gasto
- **Gráfico de balance**: Balance actual de todas las cuentas (Bar Chart)
- **Gráfico de categorías**: Distribución de gastos por categoría (Pie Chart)
- **Gráfico temporal**: Gastos por mes de los últimos 6 meses (Line Chart)
- **Tabla de gastos recientes**: Últimos 10 gastos con acceso rápido

## Permisos por Rol

### Empleado
- ✅ Crear gastos
- ✅ Ver y editar sus propios gastos (solo en estado CREADO)
- ✅ Cancelar sus gastos en estado CREADO
- ❌ No puede aprobar ni generar pagos

### Supervisor
- ✅ Todo lo del Empleado
- ✅ Ver todos los gastos
- ✅ Aprobar gastos
- ✅ Generar pagos
- ✅ Cancelar cualquier gasto (excepto PAGADO)
- ❌ No puede marcar pagos como pagados
- ❌ No puede gestionar cuentas ni categorías

### Administrador
- ✅ Acceso completo
- ✅ Gestión de cuentas bancarias
- ✅ Gestión de categorías
- ✅ Marcar pagos como pagados

## Datos de Prueba Incluidos

El sistema incluye datos de prueba que se crean automáticamente mediante migraciones:

### Categorías
- Nómina
- Servicios
- Compras
- Mantenimiento

### Cuentas Bancarias
- BBVA Bancomer - Cuenta Corriente Principal ($50,000.00)
- Santander - Cuenta de Nómina ($30,000.00)

### Gastos y Pagos de Ejemplo
La migración `0003_add_sample_data` crea automáticamente:
- **25 gastos de ejemplo** con variedad de:
  - Categorías (Nómina, Servicios, Compras, Mantenimiento)
  - Estados (CREADO, APROBADO, PAGO_GENERADO, PAGADO, CANCELADO)
  - Montos (desde $500 hasta $50,000)
  - Fechas distribuidas aleatoriamente en los últimos 6 meses
- **Pagos asociados** a los gastos que tienen estado PAGO_GENERADO o PAGADO
  - Fechas de generación y pago distribuidas realísticamente
  - Referencias de pago únicas
- Datos realistas con conceptos específicos para cada categoría
- Gráficos del dashboard poblados con información histórica

#### Resetear Datos de Prueba

Si deseas eliminar todos los datos y recrearlos desde cero:

```bash
# Opción 1: Resetear completamente la base de datos
rm db.sqlite3
python manage.py migrate

# Opción 2: Solo revertir y reaplicar la migración de datos
python manage.py migrate gastos 0002_create_groups
python manage.py migrate gastos 0003_add_sample_data
```

**Nota**: Al resetear la base de datos, se perderán todos los datos, incluyendo los gastos y pagos que hayas creado manualmente.

## Acceso al Panel de Administración

El panel de administración de Django permite gestión completa de todos los modelos:

1. Accede a http://localhost:8000/admin/
2. Usa el usuario **admin** / **admin123**
3. Desde aquí puedes:
   - Crear/editar usuarios
   - Asignar usuarios a grupos
   - Gestionar todos los modelos
   - Ver permisos detallados

## Uso del Sistema

### Crear un Gasto

1. Inicia sesión con cualquier usuario
2. Navega a "Gastos" → "Nuevo Gasto"
3. Llena el formulario:
   - Concepto
   - Descripción
   - Monto
   - Categoría
4. Guarda

### Aprobar un Gasto

1. Inicia sesión como Supervisor o Administrador
2. Ve al detalle del gasto
3. Clic en botón "Aprobar"

### Generar Pago

1. Inicia sesión como Supervisor o Administrador
2. Ve al detalle de un gasto APROBADO
3. Clic en "Generar Pago"
4. Selecciona la cuenta bancaria
5. Se genera automáticamente el pago

### Marcar Pago como Pagado

1. Inicia sesión como Administrador
2. Ve a "Pagos" y selecciona un pago pendiente
3. Clic en "Marcar como Pagado"
4. Ingresa la referencia (número de transferencia, cheque, etc.)
5. El balance de la cuenta se actualiza automáticamente

## Notas Técnicas

- **Folios automáticos**: Se generan automáticamente con formato GAS-YYYY-#### y PAG-YYYY-####
- **Timezone**: Configurado a America/Mexico_City
- **Idioma**: Español (es-mx)
- **Validaciones**: Los montos deben ser mayores a 0.01
- **Protección CSRF**: Habilitada en todos los formularios
- **Signals**: Los cambios de estado se registran automáticamente en el historial

## Soporte

Para reportar problemas o sugerencias, contacta al equipo de desarrollo.

---

**Desarrollado con Django 6.0 + Bootstrap 5 + Chart.js**
