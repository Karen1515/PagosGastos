from django.contrib import admin
from .models import Categoria, CuentaBancaria, Gasto, Pago, HistorialCambio


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'descripcion', 'activo']
    list_filter = ['activo']
    search_fields = ['nombre', 'descripcion']


@admin.register(CuentaBancaria)
class CuentaBancariaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'banco', 'numero_cuenta', 'balance', 'activo', 'fecha_creacion']
    list_filter = ['activo', 'banco']
    search_fields = ['nombre', 'numero_cuenta', 'banco']
    readonly_fields = ['fecha_creacion', 'balance']


@admin.register(Gasto)
class GastoAdmin(admin.ModelAdmin):
    list_display = ['folio', 'concepto', 'monto', 'categoria', 'estado', 'creado_por', 'fecha_creacion']
    list_filter = ['estado', 'categoria', 'fecha_creacion']
    search_fields = ['folio', 'concepto', 'descripcion']
    readonly_fields = ['folio', 'fecha_creacion', 'fecha_modificacion', 'fecha_aprobacion', 'fecha_cancelacion']

    fieldsets = (
        ('Información General', {
            'fields': ('folio', 'concepto', 'descripcion', 'monto', 'categoria')
        }),
        ('Estado', {
            'fields': ('estado',)
        }),
        ('Fechas', {
            'fields': ('fecha_creacion', 'fecha_modificacion', 'fecha_aprobacion', 'fecha_cancelacion'),
            'classes': ('collapse',)
        }),
        ('Usuarios', {
            'fields': ('creado_por', 'aprobado_por', 'cancelado_por'),
            'classes': ('collapse',)
        }),
        ('Cancelación', {
            'fields': ('motivo_cancelacion',),
            'classes': ('collapse',)
        }),
    )


@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ['folio', 'gasto', 'cuenta_bancaria', 'monto', 'pagado', 'fecha_generacion', 'fecha_pago']
    list_filter = ['pagado', 'cuenta_bancaria', 'fecha_generacion']
    search_fields = ['folio', 'gasto__folio', 'gasto__concepto', 'referencia']
    readonly_fields = ['folio', 'fecha_generacion', 'fecha_pago']

    fieldsets = (
        ('Información General', {
            'fields': ('folio', 'gasto', 'cuenta_bancaria', 'monto')
        }),
        ('Estado del Pago', {
            'fields': ('pagado', 'referencia', 'pagado_por')
        }),
        ('Fechas', {
            'fields': ('fecha_generacion', 'fecha_pago'),
            'classes': ('collapse',)
        }),
        ('Notas', {
            'fields': ('notas',),
            'classes': ('collapse',)
        }),
    )


@admin.register(HistorialCambio)
class HistorialCambioAdmin(admin.ModelAdmin):
    list_display = ['gasto', 'usuario', 'accion', 'estado_anterior', 'estado_nuevo', 'fecha']
    list_filter = ['accion', 'fecha']
    search_fields = ['gasto__folio', 'usuario__username', 'detalles']
    readonly_fields = ['gasto', 'usuario', 'fecha', 'accion', 'estado_anterior', 'estado_nuevo', 'detalles']

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
