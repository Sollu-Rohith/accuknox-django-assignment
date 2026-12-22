from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import SignalAudit, SignalRecord


@receiver(post_save, sender=SignalRecord, dispatch_uid="record_signal_audit")
def write_audit(sender, instance, created, raw, using, **kwargs):
    if created and not raw:
        SignalAudit.objects.using(using).create(record=instance)
