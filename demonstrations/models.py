from django.db import models


class SignalRecord(models.Model):
    label = models.CharField(max_length=20)


class SignalAudit(models.Model):
    record = models.OneToOneField(SignalRecord, on_delete=models.CASCADE)
