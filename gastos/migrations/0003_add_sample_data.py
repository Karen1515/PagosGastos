# Generated migration for adding sample data

from django.db import migrations
from django.utils import timezone
from decimal import Decimal
from datetime import timedelta
import random


def create_sample_data(apps, schema_editor):
    """Crea datos de ejemplo para gastos y pagos"""
    User = apps.get_model('auth', 'User')
    Categoria = apps.get_model('gastos', 'Categoria')
    CuentaBancaria = apps.get_model('gastos', 'CuentaBancaria')
    Gasto = apps.get_model('gastos', 'Gasto')
    Pago = apps.get_model('gastos', 'Pago')

    # Obtener usuarios
    try:
        empleado = User.objects.get(username='empleado1')
        supervisor = User.objects.get(username='supervisor1')
        admin = User.objects.get(username='administrador1')
    except User.DoesNotExist:
        # Si los usuarios no existen, crear uno básico
        empleado = User.objects.create_user(
            username='empleado1',
            password='empleado123',
            email='empleado1@example.com'
        )
        supervisor = empleado
        admin = empleado

    # Obtener categorías
    categorias = list(Categoria.objects.all())
    if not categorias:
        # Crear categorías si no existen
        categorias = [
            Categoria.objects.create(nombre='Nómina', descripcion='Gastos de nómina'),
            Categoria.objects.create(nombre='Servicios', descripcion='Gastos de servicios'),
            Categoria.objects.create(nombre='Compras', descripcion='Gastos de compras'),
            Categoria.objects.create(nombre='Mantenimiento', descripcion='Gastos de mantenimiento'),
        ]

    # Obtener cuentas bancarias
    cuentas = list(CuentaBancaria.objects.all())
    if not cuentas:
        # Crear cuentas si no existen
        cuentas = [
            CuentaBancaria.objects.create(
                nombre='Cuenta Corriente Principal',
                numero_cuenta='0123456789',
                banco='BBVA Bancomer',
                balance=Decimal('50000.00')
            )
        ]

    # Datos de ejemplo para gastos
    conceptos_por_categoria = {
        'Nómina': [
            'Pago de nómina quincenal',
            'Aguinaldo empleados',
            'Prima vacacional',
            'Bonos de productividad',
            'Pago de horas extras',
        ],
        'Servicios': [
            'Servicio de internet empresarial',
            'Consumo de energía eléctrica',
            'Servicio de agua',
            'Servicio de telefonía',
            'Servicio de limpieza',
            'Hosting y dominio web',
        ],
        'Compras': [
            'Compra de equipo de cómputo',
            'Material de oficina',
            'Mobiliario de oficina',
            'Licencias de software',
            'Equipos de seguridad',
            'Suministros de cafetería',
        ],
        'Mantenimiento': [
            'Mantenimiento de aires acondicionados',
            'Reparación de equipo de cómputo',
            'Mantenimiento preventivo de vehículos',
            'Reparación de instalaciones',
            'Servicio de fumigación',
        ],
    }

    descripciones = [
        'Gasto necesario para operaciones normales de la empresa.',
        'Inversión requerida para el funcionamiento del departamento.',
        'Compra autorizada según presupuesto aprobado.',
        'Servicio contratado para mejorar la productividad.',
        'Mantenimiento preventivo según calendario establecido.',
        'Gasto urgente requerido para continuidad operativa.',
        'Inversión estratégica para crecimiento del negocio.',
    ]

    # Lista de estados con sus pesos (probabilidad)
    estados_disponibles = [
        ('CREADO', 0.25),
        ('APROBADO', 0.20),
        ('PAGO_GENERADO', 0.25),
        ('PAGADO', 0.25),
        ('CANCELADO', 0.05),
    ]

    gastos_creados = []
    fecha_actual = timezone.now()
    fecha_inicio = fecha_actual - timedelta(days=180)  # Comenzar hace 6 meses

    # Obtener el año actual
    year = timezone.now().year

    # Generar fechas aleatorias únicas para cada gasto
    fechas_creacion = []
    for i in range(25):
        # Generar fecha aleatoria entre hace 6 meses y ahora
        dias_aleatorios = random.randint(0, 180)
        horas_aleatorias = random.randint(0, 23)
        minutos_aleatorios = random.randint(0, 59)
        fecha = fecha_inicio + timedelta(
            days=dias_aleatorios,
            hours=horas_aleatorias,
            minutes=minutos_aleatorios
        )
        fechas_creacion.append(fecha)

    # Ordenar las fechas para que los folios sean coherentes
    fechas_creacion.sort()

    # Crear 25 gastos de ejemplo
    for i in range(25):
        # Seleccionar categoría aleatoria
        categoria = random.choice(categorias)
        categoria_nombre = categoria.nombre

        # Seleccionar concepto según la categoría
        if categoria_nombre in conceptos_por_categoria:
            concepto = random.choice(conceptos_por_categoria[categoria_nombre])
        else:
            concepto = f'Gasto de {categoria_nombre}'

        # Generar monto aleatorio entre 500 y 50000
        monto = Decimal(str(round(random.uniform(500, 50000), 2)))

        # Seleccionar descripción aleatoria
        descripcion = random.choice(descripciones)

        # Seleccionar estado basado en pesos
        estado = random.choices(
            [e[0] for e in estados_disponibles],
            weights=[e[1] for e in estados_disponibles],
            k=1
        )[0]

        # Usar la fecha pre-generada
        fecha_creacion = fechas_creacion[i]

        # Generar folio único manualmente
        # Obtener el último gasto existente para determinar el número de folio
        ultimo_gasto = Gasto.objects.filter(
            folio__startswith=f'GAS-{year}'
        ).order_by('-folio').first()

        if ultimo_gasto:
            ultimo_numero = int(ultimo_gasto.folio.split('-')[-1])
            nuevo_numero = ultimo_numero + 1
        else:
            nuevo_numero = 1 + i  # Comenzar desde 1 + índice

        folio = f'GAS-{year}-{nuevo_numero:04d}'

        # Crear el gasto con folio explícito
        gasto = Gasto(
            folio=folio,
            concepto=concepto,
            descripcion=descripcion,
            monto=monto,
            categoria=categoria,
            estado=estado,
            creado_por=empleado,
        )
        gasto.save()

        # Actualizar las fechas usando update para evitar auto_now
        Gasto.objects.filter(pk=gasto.pk).update(
            fecha_creacion=fecha_creacion,
            fecha_modificacion=fecha_creacion
        )

        # Recargar el gasto para tener las fechas actualizadas
        gasto.refresh_from_db()

        # Actualizar campos según el estado
        if estado in ['APROBADO', 'PAGO_GENERADO', 'PAGADO']:
            # Fecha de aprobación entre 1 y 7 días después de la creación
            dias_aprobacion = random.randint(1, 7)
            horas_aprobacion = random.randint(0, 23)
            fecha_aprobacion = fecha_creacion + timedelta(
                days=dias_aprobacion,
                hours=horas_aprobacion
            )

            Gasto.objects.filter(pk=gasto.pk).update(
                aprobado_por=supervisor,
                fecha_aprobacion=fecha_aprobacion
            )
            gasto.refresh_from_db()

        if estado == 'CANCELADO':
            # Fecha de cancelación entre 1 y 10 días después de la creación
            dias_cancelacion = random.randint(1, 10)
            horas_cancelacion = random.randint(0, 23)
            fecha_cancelacion = fecha_creacion + timedelta(
                days=dias_cancelacion,
                hours=horas_cancelacion
            )
            motivos = [
                'Gasto duplicado',
                'Presupuesto insuficiente',
                'Cancelado por el solicitante',
                'Ya no es necesario',
                'Error en el monto solicitado',
            ]

            Gasto.objects.filter(pk=gasto.pk).update(
                cancelado_por=supervisor,
                fecha_cancelacion=fecha_cancelacion,
                motivo_cancelacion=random.choice(motivos)
            )
            gasto.refresh_from_db()

        gastos_creados.append((gasto, estado))

    # Crear pagos para los gastos que lo requieren
    contador_pagos = 0
    for gasto, estado in gastos_creados:
        if estado in ['PAGO_GENERADO', 'PAGADO']:
            cuenta = random.choice(cuentas)

            # Generar folio único para el pago
            ultimo_pago = Pago.objects.filter(
                folio__startswith=f'PAG-{year}'
            ).order_by('-folio').first()

            if ultimo_pago:
                ultimo_numero_pago = int(ultimo_pago.folio.split('-')[-1])
                nuevo_numero_pago = ultimo_numero_pago + 1
            else:
                nuevo_numero_pago = 1 + contador_pagos

            folio_pago = f'PAG-{year}-{nuevo_numero_pago:04d}'
            contador_pagos += 1

            # Fecha de generación entre 1 y 5 días después de la aprobación
            dias_generacion = random.randint(1, 5)
            horas_generacion = random.randint(0, 23)
            fecha_generacion_pago = gasto.fecha_aprobacion + timedelta(
                days=dias_generacion,
                hours=horas_generacion
            )

            # Crear el pago con folio explícito
            pago = Pago(
                folio=folio_pago,
                gasto=gasto,
                cuenta_bancaria=cuenta,
                monto=gasto.monto,
            )
            pago.save()

            # Actualizar fecha de generación usando update para evitar auto_now_add
            Pago.objects.filter(pk=pago.pk).update(
                fecha_generacion=fecha_generacion_pago
            )
            pago.refresh_from_db()

            # Si el estado es PAGADO, marcar el pago como pagado
            if estado == 'PAGADO':
                # Fecha de pago entre 1 y 10 días después de la generación
                dias_pago = random.randint(1, 10)
                horas_pago = random.randint(0, 23)
                fecha_pago_final = fecha_generacion_pago + timedelta(
                    days=dias_pago,
                    hours=horas_pago
                )

                Pago.objects.filter(pk=pago.pk).update(
                    pagado=True,
                    fecha_pago=fecha_pago_final,
                    referencia=f'REF{random.randint(100000, 999999)}',
                    pagado_por=admin,
                    notas='Pago procesado correctamente'
                )
                pago.refresh_from_db()

    print(f'Se crearon {len(gastos_creados)} gastos de ejemplo')
    print(f'Estados: CREADO={sum(1 for _, e in gastos_creados if e == "CREADO")}, '
          f'APROBADO={sum(1 for _, e in gastos_creados if e == "APROBADO")}, '
          f'PAGO_GENERADO={sum(1 for _, e in gastos_creados if e == "PAGO_GENERADO")}, '
          f'PAGADO={sum(1 for _, e in gastos_creados if e == "PAGADO")}, '
          f'CANCELADO={sum(1 for _, e in gastos_creados if e == "CANCELADO")}')


def delete_sample_data(apps, schema_editor):
    """Elimina los datos de ejemplo creados"""
    Gasto = apps.get_model('gastos', 'Gasto')
    Pago = apps.get_model('gastos', 'Pago')

    # Eliminar todos los pagos y gastos
    Pago.objects.all().delete()
    Gasto.objects.all().delete()
    print('Datos de ejemplo eliminados')


class Migration(migrations.Migration):

    dependencies = [
        ('gastos', '0002_create_groups'),
    ]

    operations = [
        migrations.RunPython(create_sample_data, delete_sample_data),
    ]
