from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from .models import Gasto, HistorialCambio


@receiver(pre_save, sender=Gasto)
def track_gasto_changes(sender, instance, **kwargs):
    """
    Signal para rastrear cambios en el modelo Gasto antes de guardar.
    Guarda el estado anterior para poder compararlo después.
    """
    if instance.pk:
        try:
            instance._pre_save_estado = Gasto.objects.get(pk=instance.pk).estado
        except Gasto.DoesNotExist:
            instance._pre_save_estado = None
    else:
        instance._pre_save_estado = None
