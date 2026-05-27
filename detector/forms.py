import os

from django import forms

from .models import DetectionHistory


class DetectionUploadForm(forms.ModelForm):
    class Meta:
        model = DetectionHistory
        fields = ["uploaded_image"]
        widgets = {
            "uploaded_image": forms.ClearableFileInput(
                attrs={"class": "form-control", "accept": ".jpg,.jpeg,.png"}
            )
        }

    def clean_uploaded_image(self):
        """
        Accept only JPG, JPEG, and PNG files for this project.
        """
        uploaded_image = self.cleaned_data["uploaded_image"]
        extension = os.path.splitext(uploaded_image.name)[1].lower()
        allowed_extensions = [".jpg", ".jpeg", ".png"]

        if extension not in allowed_extensions:
            raise forms.ValidationError(
                "Only JPG, JPEG, and PNG image files are allowed."
            )

        return uploaded_image
