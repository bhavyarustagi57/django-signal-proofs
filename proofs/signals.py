from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Order, Receipt


@receiver(post_save, sender=Order)
def issue_receipt(sender, instance, created, using, raw, **kwargs):
    if created and not raw:
        Receipt.objects.using(using).create(order_reference=instance.reference)
