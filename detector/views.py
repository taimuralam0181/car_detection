import os
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render

from .detector_ai import detect_car
from .forms import DetectionUploadForm
from .models import DetectionHistory


PROCESSING_STEPS = [
    "Load image using OpenCV from storage.",
    "Validate that the uploaded image is readable.",
    "Resize image for faster and stable detection.",
    "Convert BGR image to RGB format.",
    "Apply Gaussian Blur for noise reduction.",
    "Enhance contrast using CLAHE.",
    "Run YOLOv8 pretrained model.",
    "Filter only the 'car' class.",
    "Ignore bus, truck, motorcycle, bicycle, person, train, and all other objects.",
    "Draw bounding box only around cars.",
    "Save processed image inside media/results.",
    "Return final detection status.",
]


def dashboard_view(request):
    """
    Show the dashboard with upload form, summary cards, and recent history.
    """
    form = DetectionUploadForm()
    history_queryset = DetectionHistory.objects.all()

    total_uploaded_images = history_queryset.count()
    total_car_detected_count = (
        history_queryset.aggregate(total=Sum("car_count")).get("total") or 0
    )
    total_no_car_count = history_queryset.filter(car_detected=False).aggregate(
        total=Count("id")
    )["total"]
    recent_history = history_queryset[:5]

    context = {
        "form": form,
        "total_uploaded_images": total_uploaded_images,
        "total_car_detected_count": total_car_detected_count,
        "total_no_car_count": total_no_car_count,
        "recent_history": recent_history,
    }
    return render(request, "detector/dashboard.html", context)


def upload_detection_view(request):
    """
    Accept uploaded image, run the AI detector, and save detection history.
    """
    if request.method != "POST":
        return redirect("detector:dashboard")

    form = DetectionUploadForm(request.POST, request.FILES)
    if not form.is_valid():
        for _, error_list in form.errors.items():
            for error in error_list:
                messages.error(request, error)
        return redirect("detector:dashboard")

    detection_history = form.save(commit=False)
    detection_history.save()

    uploaded_image_path = detection_history.uploaded_image.path
    uploaded_extension = Path(uploaded_image_path).suffix.lower()
    output_filename = f"result_{detection_history.pk}{uploaded_extension}"
    relative_output_path = os.path.join("results", output_filename)
    absolute_output_path = os.path.join(settings.MEDIA_ROOT, relative_output_path)

    detection_result = detect_car(uploaded_image_path, absolute_output_path)

    if detection_result["message"].startswith("Detection failed") or detection_result[
        "message"
    ].startswith("The uploaded image"):
        detection_history.delete()
        messages.error(request, detection_result["message"])
        return redirect("detector:dashboard")

    detection_history.result_image.name = relative_output_path.replace("\\", "/")
    detection_history.car_detected = detection_result["car_detected"]
    detection_history.car_count = detection_result["car_count"]
    detection_history.confidence_score = detection_result["confidence_score"]
    detection_history.save()

    if detection_history.car_detected:
        messages.success(request, "Detection completed. Car found in the image.")
    else:
        messages.warning(request, "Detection completed. No car found in the image.")

    return redirect("detector:result", pk=detection_history.pk)


def result_view(request, pk):
    """
    Show the original image, processed image, and final detection summary.
    """
    detection = get_object_or_404(DetectionHistory, pk=pk)
    context = {
        "detection": detection,
        "processing_steps": PROCESSING_STEPS,
    }
    return render(request, "detector/result.html", context)


def history_view(request):
    """
    Show all previous detections in a clean history table.
    """
    history_queryset = DetectionHistory.objects.all()
    context = {
        "history_list": history_queryset,
    }
    return render(request, "detector/history.html", context)
