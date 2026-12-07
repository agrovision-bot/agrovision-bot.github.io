# -*- coding: utf-8 -*-
"""AgroVision Bot - verilənlər bazası modelləri."""
from django.db import models


class DetectionResult(models.Model):
    """Hər bir detekt nəticəsinin saxlanması."""

    STATUS_CHOICES = [
        ("saglam", "Sağlam"),
        ("xestelik_var", "Xəstəlik əlaməti"),
        ("terevverici_var", "Zərərverici (unlu bit)"),
    ]

    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="saglam")
    total = models.IntegerField(default=0)
    classes = models.TextField(blank=True)      # JSON: ["unlu_bit", ...]
    detections = models.TextField(blank=True)   # JSON: bbox və confidence
    image = models.ImageField(upload_to="detections/", blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.created_at:%Y-%m-%d %H:%M} - {self.status} ({self.total})"


class RobotCommand(models.Model):
    """Veb interfeysdən robota göndərilən əmr."""

    COMMAND_CHOICES = [
        ("detect", "Detect"),
        ("F", "İrəli"),
        ("B", "Geri"),
        ("L", "Sol"),
        ("R", "Sağ"),
        ("S", "Dayan"),
    ]

    command = models.CharField(max_length=10, choices=COMMAND_CHOICES, default="detect")
    executed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.command} - {'icra olundu' if self.executed else 'gözləyir'}"
