from django.contrib import admin

from .models import DetectionHistory


@admin.register(DetectionHistory)
class DetectionHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "car_detected",
        "car_count",
        "confidence_score",
        "uploaded_at",
    )
    list_filter = ("car_detected", "uploaded_at")
    search_fields = ("id",)
    readonly_fields = ("uploaded_at",)
