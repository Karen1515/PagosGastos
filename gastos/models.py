from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator
from decimal import Decimal


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class CuentaBancaria(models.Model):
    nombre = models.CharField(max_length=200)
    numero_cuenta = models.CharField(max_length=50, unique=True)
    banco = models.CharField(max_length=100)
    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Cuenta Bancaria'
        verbose_name_plural = 'Cuentas Bancarias'
        ordering = ['banco', 'nombre']

    def __str__(self):
        return f"{self.banco} - {self.nombre} ({self.numero_cuenta})"

    def actualizar_balance(self, monto, operacion='restar'):
        """Actualiza el balance de la cuenta"""
        if operacion == 'restar':
            self.balance -= monto
        elif operacion == 'sumar':
            self.balance += monto
        self.save()


class Gasto(models.Model):
    # Estados del gasto
    CREADO = 'CREADO'
    APROBADO = 'APROBADO'
    PAGO_GENERADO = 'PAGO_GENERADO'
    PAGADO = 'PAGADO'
    CANCELADO = 'CANCELADO'

    ESTADO_CHOICES = [
        (CREADO, 'Creado'),
        (APROBADO, 'Aprobado'),
        (PAGO_GENERADO, 'Pago Generado'),
        (PAGADO, 'Pagado'),
        (CANCELADO, 'Cancelado'),
    ]

    folio = models.CharField(max_length=20, unique=True, editable=False)
    concepto = models.CharField(max_length=200)
    descripcion = models.TextField()
    monto = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='gastos'
    )
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default=CREADO
    )

    # Fechas
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)
    fecha_aprobacion = models.DateTimeField(null=True, blank=True)

    # Usuarios
    creado_por = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='gastos_creados'
    )
    aprobado_por = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='gastos_aprobados',
        null=True,
        blank=True
    )

    # Cancelación
    motivo_cancelacion = models.TextField(blank=True)
    cancelado_por = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='gastos_cancelados',
        null=True,
        blank=True
    )
    fecha_cancelacion = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Gasto'
        verbose_name_plural = 'Gastos'
        ordering = ['-fecha_creacion']
        permissions = [
            ('puede_aprobar_gasto', 'Puede aprobar gastos'),
            ('puede_cancelar_gasto', 'Puede cancelar gastos'),
        ]

    def __str__(self):
        return f"{self.folio} - {self.concepto} (${self.monto})"

    def save(self, *args, **kwargs):
        if not self.folio:
            # Generar folio automático
            year = timezone.now().year
            ultimo_gasto = Gasto.objects.filter(
                folio__startswith=f'GAS-{year}'
            ).order_by('-folio').first()

            if ultimo_gasto:
                ultimo_numero = int(ultimo_gasto.folio.split('-')[-1])
                nuevo_numero = ultimo_numero + 1
            else:
                nuevo_numero = 1

            self.folio = f'GAS-{year}-{nuevo_numero:04d}'

        super().save(*args, **kwargs)

    def puede_aprobar(self):
        """Verifica si el gasto puede ser aprobado"""
        return self.estado == self.CREADO

    def aprobar(self, usuario):
        """Aprueba el gasto"""
        if not self.puede_aprobar():
            raise ValueError("El gasto no puede ser aprobado en su estado actual")

        self.estado = self.APROBADO
        self.aprobado_por = usuario
        self.fecha_aprobacion = timezone.now()
        self.save()

        return True

    def puede_generar_pago(self):
        """Verifica si se puede generar un pago para este gasto"""
        return self.estado == self.APROBADO

    def generar_pago(self, cuenta_bancaria, usuario=None):
        """Genera un pago asociado al gasto"""
        if not self.puede_generar_pago():
            raise ValueError("El gasto debe estar aprobado para generar un pago")

        # Verificar que no exista ya un pago
        if hasattr(self, 'pago'):
            raise ValueError("Ya existe un pago asociado a este gasto")

        # Crear el pago
        pago = Pago.objects.create(
            gasto=self,
            cuenta_bancaria=cuenta_bancaria,
            monto=self.monto
        )

        # Actualizar estado del gasto
        self.estado = self.PAGO_GENERADO
        self.save()

        return pago

    def puede_cancelar(self):
        """Verifica si el gasto puede ser cancelado"""
        return self.estado != self.PAGADO

    def cancelar(self, motivo, usuario):
        """Cancela el gasto"""
        if not self.puede_cancelar():
            raise ValueError("Un gasto pagado no puede ser cancelado")

        self.estado = self.CANCELADO
        self.motivo_cancelacion = motivo
        self.cancelado_por = usuario
        self.fecha_cancelacion = timezone.now()
        self.save()

        return True


class Pago(models.Model):
    folio = models.CharField(max_length=20, unique=True, editable=False)
    gasto = models.OneToOneField(
        Gasto,
        on_delete=models.PROTECT,
        related_name='pago'
    )
    cuenta_bancaria = models.ForeignKey(
        CuentaBancaria,
        on_delete=models.PROTECT,
        related_name='pagos'
    )
    monto = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )

    # Fechas
    fecha_generacion = models.DateTimeField(auto_now_add=True)
    fecha_pago = models.DateTimeField(null=True, blank=True)

    # Estado
    pagado = models.BooleanField(default=False)

    # Información del pago
    referencia = models.CharField(max_length=100, blank=True)
    notas = models.TextField(blank=True)
    pagado_por = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='pagos_realizados',
        null=True,
        blank=True
    )

    class Meta:
        verbose_name = 'Pago'
        verbose_name_plural = 'Pagos'
        ordering = ['-fecha_generacion']
        permissions = [
            ('puede_marcar_pagado', 'Puede marcar pagos como pagados'),
        ]

    def __str__(self):
        return f"{self.folio} - {self.gasto.concepto} (${self.monto})"

    def save(self, *args, **kwargs):
        if not self.folio:
            # Generar folio automático
            year = timezone.now().year
            ultimo_pago = Pago.objects.filter(
                folio__startswith=f'PAG-{year}'
            ).order_by('-folio').first()

            if ultimo_pago:
                ultimo_numero = int(ultimo_pago.folio.split('-')[-1])
                nuevo_numero = ultimo_numero + 1
            else:
                nuevo_numero = 1

            self.folio = f'PAG-{year}-{nuevo_numero:04d}'

        super().save(*args, **kwargs)

    def marcar_como_pagado(self, referencia, usuario):
        """Marca el pago como realizado y actualiza el balance de la cuenta"""
        if self.pagado:
            raise ValueError("Este pago ya fue marcado como pagado")

        # Actualizar estado del pago
        self.pagado = True
        self.fecha_pago = timezone.now()
        self.referencia = referencia
        self.pagado_por = usuario
        self.save()

        # Actualizar balance de la cuenta bancaria
        self.cuenta_bancaria.actualizar_balance(self.monto, operacion='restar')

        # Actualizar estado del gasto
        self.gasto.estado = Gasto.PAGADO
        self.gasto.save()

        return True


class HistorialCambio(models.Model):
    gasto = models.ForeignKey(
        Gasto,
        on_delete=models.CASCADE,
        related_name='historial'
    )
    usuario = models.ForeignKey(
        User,
        on_delete=models.PROTECT
    )
    fecha = models.DateTimeField(auto_now_add=True)
    accion = models.CharField(max_length=50)
    estado_anterior = models.CharField(max_length=20, blank=True)
    estado_nuevo = models.CharField(max_length=20, blank=True)
    detalles = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Historial de Cambio'
        verbose_name_plural = 'Historial de Cambios'
        ordering = ['-fecha']

    def __str__(self):
        return f"{self.gasto.folio} - {self.accion} por {self.usuario.username}"
