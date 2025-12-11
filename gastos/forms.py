from django import forms
from .models import Gasto, Pago, CuentaBancaria, Categoria


class GastoForm(forms.ModelForm):
    class Meta:
        model = Gasto
        fields = ['concepto', 'descripcion', 'monto', 'categoria']
        widgets = {
            'concepto': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Compra de equipo de oficina'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Descripción detallada del gasto...'
            }),
            'monto': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01',
                'placeholder': '0.00'
            }),
            'categoria': forms.Select(attrs={
                'class': 'form-select'
            }),
        }
        labels = {
            'concepto': 'Concepto del Gasto',
            'descripcion': 'Descripción',
            'monto': 'Monto ($)',
            'categoria': 'Categoría',
        }


class GenerarPagoForm(forms.Form):
    cuenta_bancaria = forms.ModelChoiceField(
        queryset=CuentaBancaria.objects.filter(activo=True),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Cuenta Bancaria',
        help_text='Selecciona la cuenta desde la cual se realizará el pago'
    )


class MarcarPagadoForm(forms.Form):
    referencia = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: Transferencia #12345, Cheque #678'
        }),
        label='Referencia de Pago',
        help_text='Número de transferencia, cheque, o cualquier otra referencia'
    )
    notas = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Notas adicionales sobre el pago...'
        }),
        label='Notas (Opcional)'
    )


class CancelarGastoForm(forms.Form):
    motivo = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Explica el motivo de la cancelación...'
        }),
        label='Motivo de Cancelación',
        help_text='Este campo es obligatorio'
    )


class CuentaBancariaForm(forms.ModelForm):
    class Meta:
        model = CuentaBancaria
        fields = ['nombre', 'numero_cuenta', 'banco', 'balance', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Cuenta Corriente Principal'
            }),
            'numero_cuenta': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 1234567890'
            }),
            'banco': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: BBVA Bancomer'
            }),
            'balance': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.00',
                'placeholder': '0.00'
            }),
            'activo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'nombre': 'Nombre de la Cuenta',
            'numero_cuenta': 'Número de Cuenta',
            'banco': 'Banco',
            'balance': 'Balance Inicial ($)',
            'activo': 'Cuenta Activa',
        }


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Nómina, Servicios, Compras'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Descripción de la categoría...'
            }),
            'activo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'nombre': 'Nombre de la Categoría',
            'descripcion': 'Descripción',
            'activo': 'Categoría Activa',
        }


class FiltroGastosForm(forms.Form):
    estado = forms.ChoiceField(
        choices=[('', 'Todos')] + Gasto.ESTADO_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'}),
        label='Estado'
    )
    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.filter(activo=True),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'}),
        label='Categoría',
        empty_label='Todas'
    )
    fecha_desde = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-sm',
            'type': 'date'
        }),
        label='Desde'
    )
    fecha_hasta = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-sm',
            'type': 'date'
        }),
        label='Hasta'
    )
