from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
import json

from .models import Gasto, Pago, CuentaBancaria, Categoria, HistorialCambio
from .forms import (
    GastoForm, GenerarPagoForm, MarcarPagadoForm, CancelarGastoForm,
    CuentaBancariaForm, CategoriaForm, FiltroGastosForm
)
from .decorators import group_required


@login_required
def dashboard(request):
    """Dashboard principal con estadísticas y gráficos"""

    # Estadísticas de gastos por estado
    gastos_por_estado = {
        'creado': Gasto.objects.filter(estado=Gasto.CREADO).count(),
        'aprobado': Gasto.objects.filter(estado=Gasto.APROBADO).count(),
        'pago_generado': Gasto.objects.filter(estado=Gasto.PAGO_GENERADO).count(),
        'pagado': Gasto.objects.filter(estado=Gasto.PAGADO).count(),
        'cancelado': Gasto.objects.filter(estado=Gasto.CANCELADO).count(),
    }

    # Total de montos por estado
    montos_por_estado = Gasto.objects.values('estado').annotate(
        total=Sum('monto')
    )

    # Gastos por categoría
    gastos_por_categoria = Categoria.objects.annotate(
        total_gastos=Count('gastos'),
        monto_total=Sum('gastos__monto')
    ).filter(total_gastos__gt=0)

    # Balance total de cuentas
    balance_total = CuentaBancaria.objects.filter(activo=True).aggregate(
        total=Sum('balance')
    )['total'] or 0

    # Cuentas bancarias con balance
    cuentas = CuentaBancaria.objects.filter(activo=True)

    # Gastos recientes
    gastos_recientes = Gasto.objects.all()[:10]

    # Pagos pendientes
    pagos_pendientes = Pago.objects.filter(pagado=False).count()

    # Gráfico de gastos por mes (últimos 6 meses)
    fecha_hace_6_meses = timezone.now() - timedelta(days=180)
    gastos_por_mes = Gasto.objects.filter(
        fecha_creacion__gte=fecha_hace_6_meses
    ).extra(
        select={'mes': "strftime('%%Y-%%m', fecha_creacion)"}
    ).values('mes').annotate(
        total=Sum('monto'),
        cantidad=Count('id')
    ).order_by('mes')

    context = {
        'gastos_por_estado': gastos_por_estado,
        'montos_por_estado': list(montos_por_estado),
        'gastos_por_categoria': gastos_por_categoria,
        'balance_total': balance_total,
        'cuentas': cuentas,
        'gastos_recientes': gastos_recientes,
        'pagos_pendientes': pagos_pendientes,
        'gastos_por_mes': list(gastos_por_mes),
    }

    return render(request, 'gastos/dashboard.html', context)


# ==================== VISTAS DE GASTOS ====================

@login_required
def gasto_list(request):
    """Lista de gastos con filtros"""
    gastos = Gasto.objects.all()

    # Filtrar por usuario si es empleado
    user_groups = request.user.groups.values_list('name', flat=True)
    if 'Empleado' in user_groups and 'Supervisor' not in user_groups and 'Administrador' not in user_groups:
        gastos = gastos.filter(creado_por=request.user)

    # Aplicar filtros
    form = FiltroGastosForm(request.GET)
    if form.is_valid():
        if form.cleaned_data.get('estado'):
            gastos = gastos.filter(estado=form.cleaned_data['estado'])
        if form.cleaned_data.get('categoria'):
            gastos = gastos.filter(categoria=form.cleaned_data['categoria'])
        if form.cleaned_data.get('fecha_desde'):
            gastos = gastos.filter(fecha_creacion__gte=form.cleaned_data['fecha_desde'])
        if form.cleaned_data.get('fecha_hasta'):
            gastos = gastos.filter(fecha_creacion__lte=form.cleaned_data['fecha_hasta'])

    context = {
        'gastos': gastos,
        'form': form,
    }
    return render(request, 'gastos/gasto_list.html', context)


@login_required
def gasto_detail(request, pk):
    """Detalle de un gasto con historial"""
    gasto = get_object_or_404(Gasto, pk=pk)

    # Verificar permisos: empleados solo ven sus propios gastos
    user_groups = request.user.groups.values_list('name', flat=True)
    if 'Empleado' in user_groups and 'Supervisor' not in user_groups and 'Administrador' not in user_groups:
        if gasto.creado_por != request.user:
            messages.error(request, 'No tienes permiso para ver este gasto.')
            return redirect('gasto_list')

    context = {
        'gasto': gasto,
    }
    return render(request, 'gastos/gasto_detail.html', context)


@login_required
def gasto_create(request):
    """Crear nuevo gasto"""
    if request.method == 'POST':
        form = GastoForm(request.POST)
        if form.is_valid():
            gasto = form.save(commit=False)
            gasto.creado_por = request.user
            gasto.save()

            # Registrar en historial
            HistorialCambio.objects.create(
                gasto=gasto,
                usuario=request.user,
                accion='Creado',
                estado_nuevo=gasto.estado,
                detalles=f'Gasto creado con folio {gasto.folio}'
            )

            messages.success(request, f'Gasto {gasto.folio} creado exitosamente.')
            return redirect('gasto_detail', pk=gasto.pk)
    else:
        form = GastoForm()

    return render(request, 'gastos/gasto_form.html', {'form': form, 'accion': 'Crear'})


@login_required
def gasto_edit(request, pk):
    """Editar gasto (solo en estado CREADO)"""
    gasto = get_object_or_404(Gasto, pk=pk)

    # Solo el creador puede editar y solo si está en estado CREADO
    if gasto.creado_por != request.user:
        messages.error(request, 'Solo el creador puede editar este gasto.')
        return redirect('gasto_detail', pk=pk)

    if gasto.estado != Gasto.CREADO:
        messages.error(request, 'Solo se pueden editar gastos en estado CREADO.')
        return redirect('gasto_detail', pk=pk)

    if request.method == 'POST':
        form = GastoForm(request.POST, instance=gasto)
        if form.is_valid():
            form.save()

            # Registrar en historial
            HistorialCambio.objects.create(
                gasto=gasto,
                usuario=request.user,
                accion='Modificado',
                estado_anterior=gasto.estado,
                estado_nuevo=gasto.estado,
                detalles='Gasto modificado'
            )

            messages.success(request, 'Gasto actualizado exitosamente.')
            return redirect('gasto_detail', pk=pk)
    else:
        form = GastoForm(instance=gasto)

    return render(request, 'gastos/gasto_form.html', {'form': form, 'accion': 'Editar', 'gasto': gasto})


@login_required
@group_required('Supervisor', 'Administrador')
def gasto_aprobar(request, pk):
    """Aprobar un gasto"""
    gasto = get_object_or_404(Gasto, pk=pk)

    if not gasto.puede_aprobar():
        messages.error(request, 'Este gasto no puede ser aprobado.')
        return redirect('gasto_detail', pk=pk)

    try:
        estado_anterior = gasto.estado
        gasto.aprobar(request.user)

        # Registrar en historial
        HistorialCambio.objects.create(
            gasto=gasto,
            usuario=request.user,
            accion='Aprobado',
            estado_anterior=estado_anterior,
            estado_nuevo=gasto.estado,
            detalles=f'Gasto aprobado por {request.user.username}'
        )

        messages.success(request, f'Gasto {gasto.folio} aprobado exitosamente.')
    except ValueError as e:
        messages.error(request, str(e))

    return redirect('gasto_detail', pk=pk)


@login_required
@group_required('Supervisor', 'Administrador')
def gasto_generar_pago(request, pk):
    """Generar pago para un gasto aprobado"""
    gasto = get_object_or_404(Gasto, pk=pk)

    if not gasto.puede_generar_pago():
        messages.error(request, 'El gasto debe estar aprobado para generar un pago.')
        return redirect('gasto_detail', pk=pk)

    if request.method == 'POST':
        form = GenerarPagoForm(request.POST)
        if form.is_valid():
            try:
                estado_anterior = gasto.estado
                cuenta = form.cleaned_data['cuenta_bancaria']
                pago = gasto.generar_pago(cuenta, request.user)

                # Registrar en historial
                HistorialCambio.objects.create(
                    gasto=gasto,
                    usuario=request.user,
                    accion='Pago Generado',
                    estado_anterior=estado_anterior,
                    estado_nuevo=gasto.estado,
                    detalles=f'Pago {pago.folio} generado para cuenta {cuenta.nombre}'
                )

                messages.success(request, f'Pago {pago.folio} generado exitosamente.')
                return redirect('pago_detail', pk=pago.pk)
            except ValueError as e:
                messages.error(request, str(e))
                return redirect('gasto_detail', pk=pk)
    else:
        form = GenerarPagoForm()

    return render(request, 'gastos/generar_pago.html', {'form': form, 'gasto': gasto})


@login_required
def gasto_cancelar(request, pk):
    """Cancelar un gasto"""
    gasto = get_object_or_404(Gasto, pk=pk)

    if not gasto.puede_cancelar():
        messages.error(request, 'Este gasto no puede ser cancelado.')
        return redirect('gasto_detail', pk=pk)

    # Verificar permisos
    user_groups = request.user.groups.values_list('name', flat=True)
    if gasto.estado != Gasto.CREADO:
        if 'Supervisor' not in user_groups and 'Administrador' not in user_groups:
            messages.error(request, 'Solo supervisores o administradores pueden cancelar gastos aprobados.')
            return redirect('gasto_detail', pk=pk)

    if request.method == 'POST':
        form = CancelarGastoForm(request.POST)
        if form.is_valid():
            try:
                estado_anterior = gasto.estado
                gasto.cancelar(form.cleaned_data['motivo'], request.user)

                # Registrar en historial
                HistorialCambio.objects.create(
                    gasto=gasto,
                    usuario=request.user,
                    accion='Cancelado',
                    estado_anterior=estado_anterior,
                    estado_nuevo=gasto.estado,
                    detalles=f'Motivo: {form.cleaned_data["motivo"]}'
                )

                messages.success(request, f'Gasto {gasto.folio} cancelado.')
                return redirect('gasto_detail', pk=pk)
            except ValueError as e:
                messages.error(request, str(e))
    else:
        form = CancelarGastoForm()

    return render(request, 'gastos/cancelar_gasto.html', {'form': form, 'gasto': gasto})


# ==================== VISTAS DE PAGOS ====================

@login_required
def pago_list(request):
    """Lista de pagos"""
    pagos = Pago.objects.all()

    context = {
        'pagos': pagos,
    }
    return render(request, 'gastos/pago_list.html', context)


@login_required
def pago_detail(request, pk):
    """Detalle de un pago"""
    pago = get_object_or_404(Pago, pk=pk)

    context = {
        'pago': pago,
    }
    return render(request, 'gastos/pago_detail.html', context)


@login_required
@group_required('Administrador')
def pago_marcar_pagado(request, pk):
    """Marcar un pago como pagado"""
    pago = get_object_or_404(Pago, pk=pk)

    if pago.pagado:
        messages.error(request, 'Este pago ya fue marcado como pagado.')
        return redirect('pago_detail', pk=pk)

    if request.method == 'POST':
        form = MarcarPagadoForm(request.POST)
        if form.is_valid():
            try:
                pago.marcar_como_pagado(
                    form.cleaned_data['referencia'],
                    request.user
                )

                # Actualizar notas si se proporcionaron
                if form.cleaned_data.get('notas'):
                    pago.notas = form.cleaned_data['notas']
                    pago.save()

                # Registrar en historial del gasto
                HistorialCambio.objects.create(
                    gasto=pago.gasto,
                    usuario=request.user,
                    accion='Pagado',
                    estado_anterior=Gasto.PAGO_GENERADO,
                    estado_nuevo=Gasto.PAGADO,
                    detalles=f'Pago {pago.folio} marcado como pagado. Ref: {form.cleaned_data["referencia"]}'
                )

                messages.success(request, f'Pago {pago.folio} marcado como pagado. Balance actualizado.')
                return redirect('pago_detail', pk=pk)
            except ValueError as e:
                messages.error(request, str(e))
    else:
        form = MarcarPagadoForm()

    return render(request, 'gastos/marcar_pagado.html', {'form': form, 'pago': pago})


# ==================== VISTAS DE CUENTAS BANCARIAS ====================

@login_required
@group_required('Administrador')
def cuenta_list(request):
    """Lista de cuentas bancarias"""
    cuentas = CuentaBancaria.objects.all()

    context = {
        'cuentas': cuentas,
    }
    return render(request, 'gastos/cuenta_list.html', context)


@login_required
@group_required('Administrador')
def cuenta_detail(request, pk):
    """Detalle de cuenta bancaria con movimientos"""
    cuenta = get_object_or_404(CuentaBancaria, pk=pk)
    pagos = cuenta.pagos.all()

    context = {
        'cuenta': cuenta,
        'pagos': pagos,
    }
    return render(request, 'gastos/cuenta_detail.html', context)


@login_required
@group_required('Administrador')
def cuenta_create(request):
    """Crear nueva cuenta bancaria"""
    if request.method == 'POST':
        form = CuentaBancariaForm(request.POST)
        if form.is_valid():
            cuenta = form.save()
            messages.success(request, f'Cuenta {cuenta.nombre} creada exitosamente.')
            return redirect('cuenta_detail', pk=cuenta.pk)
    else:
        form = CuentaBancariaForm()

    return render(request, 'gastos/cuenta_form.html', {'form': form, 'accion': 'Crear'})


@login_required
@group_required('Administrador')
def cuenta_edit(request, pk):
    """Editar cuenta bancaria"""
    cuenta = get_object_or_404(CuentaBancaria, pk=pk)

    if request.method == 'POST':
        form = CuentaBancariaForm(request.POST, instance=cuenta)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cuenta actualizada exitosamente.')
            return redirect('cuenta_detail', pk=pk)
    else:
        form = CuentaBancariaForm(instance=cuenta)

    return render(request, 'gastos/cuenta_form.html', {'form': form, 'accion': 'Editar', 'cuenta': cuenta})


# ==================== VISTAS DE CATEGORÍAS ====================

@login_required
@group_required('Administrador')
def categoria_list(request):
    """Lista de categorías"""
    categorias = Categoria.objects.all()

    context = {
        'categorias': categorias,
    }
    return render(request, 'gastos/categoria_list.html', context)


@login_required
@group_required('Administrador')
def categoria_create(request):
    """Crear nueva categoría"""
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            categoria = form.save()
            messages.success(request, f'Categoría {categoria.nombre} creada exitosamente.')
            return redirect('categoria_list')
    else:
        form = CategoriaForm()

    return render(request, 'gastos/categoria_form.html', {'form': form, 'accion': 'Crear'})


@login_required
@group_required('Administrador')
def categoria_edit(request, pk):
    """Editar categoría"""
    categoria = get_object_or_404(Categoria, pk=pk)

    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría actualizada exitosamente.')
            return redirect('categoria_list')
    else:
        form = CategoriaForm(instance=categoria)

    return render(request, 'gastos/categoria_form.html', {'form': form, 'accion': 'Editar', 'categoria': categoria})
