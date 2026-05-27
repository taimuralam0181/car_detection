from django.db import models


class DetectionHistory(models.Model):
    uploaded_image = models.ImageField(upload_to="uploads/")
    result_image = models.ImageField(upload_to="results/", blank=True)
    car_detected = models.BooleanField(default=False)
    car_count = models.PositiveIntegerField(default=0)
    confidence_score = models.FloatField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"Detection #{self.pk} - Cars: {self.car_count}"
