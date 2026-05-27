import importlib
import os

import cv2


_MODEL = None


def _load_model():
    """
    Load the pretrained YOLO model only once and reuse it for future requests.
    """
    global _MODEL
    if _MODEL is None:
        try:
            ultralytics_module = importlib.import_module("ultralytics")
            yolo_class = getattr(ultralytics_module, "YOLO")
            _MODEL = yolo_class("yolov8n.pt")
        except ImportError as error:
            raise ImportError(
                "Ultralytics is not installed correctly. Run: pip install ultralytics"
            ) from error
        except Exception as error:
            raise RuntimeError(
                "YOLO model could not be loaded. Check torch/torchvision compatibility."
            ) from error
    return _MODEL


def detect_car(image_path, output_path):
    """
    Detect only cars from the given image and save the processed result image.

    Returns a dictionary with detection status, count, confidence, and message.
    """
    try:
        model = _load_model()

        # Step 1: Load image using OpenCV.
        # Comment: Load the uploaded image from storage.
        original_image = cv2.imread(image_path)

        # Step 2: Validate image.
        # Comment: Check whether the image is readable or corrupted.
        if original_image is None:
            return {
                "car_detected": False,
                "car_count": 0,
                "confidence_score": None,
                "message": "The uploaded image could not be read. It may be corrupted.",
            }

        # Step 3: Resize image.
        # Comment: Resize image to a fixed width for faster and stable detection.
        fixed_width = 960
        height, width = original_image.shape[:2]
        if width == 0:
            return {
                "car_detected": False,
                "car_count": 0,
                "confidence_score": None,
                "message": "The uploaded image has an invalid width.",
            }
        resize_ratio = fixed_width / float(width)
        resized_height = int(height * resize_ratio)
        resized_image = cv2.resize(
            original_image, (fixed_width, resized_height), interpolation=cv2.INTER_AREA
        )

        # Step 4: Convert BGR to RGB.
        # Comment: OpenCV reads images in BGR format, but AI models usually work better with RGB format.
        rgb_image = cv2.cvtColor(resized_image, cv2.COLOR_BGR2RGB)

        # Step 5: Noise reduction.
        # Comment: Apply Gaussian Blur to reduce small noise from the image.
        blurred_image = cv2.GaussianBlur(rgb_image, (5, 5), 0)

        # Step 6: Contrast enhancement.
        # Comment: Improve image contrast so the object can be detected more clearly.
        lab_image = cv2.cvtColor(blurred_image, cv2.COLOR_RGB2LAB)
        l_channel, a_channel, b_channel = cv2.split(lab_image)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced_l = clahe.apply(l_channel)
        enhanced_lab = cv2.merge((enhanced_l, a_channel, b_channel))
        enhanced_rgb_image = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2RGB)

        # Step 7: Run YOLO model.
        # Comment: Use pretrained YOLO model to detect objects in the processed image.
        results = model(enhanced_rgb_image, verbose=False)

        # Step 8: Filter only car class.
        # Comment: YOLO can detect many objects, but this project accepts only class_name == "car".
        detected_cars = []
        for result in results:
            names = result.names
            for box in result.boxes:
                class_id = int(box.cls[0].item())
                class_name = names[class_id]
                confidence = float(box.conf[0].item())

                # Step 9: Ignore other vehicles.
                # Comment: Bus, truck, motorcycle, bicycle, and other objects must not be shown in the final result.
                if class_name != "car":
                    continue

                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                detected_cars.append(
                    {
                        "bbox": (x1, y1, x2, y2),
                        "confidence": confidence,
                    }
                )

        # Prepare a copy of the resized BGR image for drawing the final output.
        output_image = resized_image.copy()

        # Step 10: Draw bounding box only for cars.
        # Comment: Draw rectangle and label only around detected cars.
        for index, car in enumerate(detected_cars, start=1):
            x1, y1, x2, y2 = car["bbox"]
            label = f"Car {index}: {car['confidence']:.2f}"
            cv2.rectangle(output_image, (x1, y1), (x2, y2), (40, 167, 69), 2)
            cv2.putText(
                output_image,
                label,
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (40, 167, 69),
                2,
            )

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Step 11: Save processed result image.
        # Comment: Store the final image with car bounding boxes inside media/results.
        cv2.imwrite(output_path, output_image)

        best_confidence = (
            max(car["confidence"] for car in detected_cars) if detected_cars else None
        )

        # Step 12: Return detection status.
        # Comment: Return True if car is found, otherwise return False.
        return {
            "car_detected": bool(detected_cars),
            "car_count": len(detected_cars),
            "confidence_score": round(best_confidence, 4) if best_confidence else None,
            "message": "Car detection completed successfully.",
        }
    except Exception as error:
        return {
            "car_detected": False,
            "car_count": 0,
            "confidence_score": None,
            "message": f"Detection failed: {error}",
        }
