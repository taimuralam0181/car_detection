# Generated manually for the CarVision project.

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="DetectionHistory",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("uploaded_image", models.ImageField(upload_to="uploads/")),
                ("result_image", models.ImageField(blank=True, upload_to="results/")),
                ("car_detected", models.BooleanField(default=False)),
                ("car_count", models.PositiveIntegerField(default=0)),
                (
                    "confidence_score",
                    models.FloatField(blank=True, null=True),
                ),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "ordering": ["-uploaded_at"],
            },
        ),
    ]
