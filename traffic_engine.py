import cv2
from ultralytics import YOLO
from collections import Counter
import streamlit as st

def load_model(model_path):
    return YOLO(model_path)
VEHICLE_CLASSES = {
    2: "Car",
    3: "Motorcycle",
    5: "Bus",
    7: "Truck"
}
COLORS = {
    "Car": (0, 255, 0),
    "Motorcycle": (255, 200, 0),
    "Bus": (0, 165, 255),
    "Truck": (255, 0, 255)
}
VEHICLE_WEIGHTS = {
    "Car": 1.0,
    "Motorcycle": 0.5,
    "Bus": 3.0,
    "Truck": 3.0
}
class TrafficEngine:

    def __init__(self, model_path="yolov8s.pt",
                 confidence=0.4, line_position=0.6):

        self.model = load_model(model_path)
        self.model.predictor = None
        self.confidence = confidence
        self.line_position = line_position

        self.counted_ids = set()
        self.previous_positions = {}
        self.vehicle_counts = Counter()

        self.up_count = 0
        self.down_count = 0
        self.peak_vehicles = 0
        self.peak_density = 0

    def traffic_status(self, density):

        if density <= 5:
            status = "LOW"

        elif density <= 12:
            status = "MODERATE"

        else:
            status = "HIGH"

        signal_time = int(
            min(90, max(15, 15 + 2.5 * density))
        )

        return status, signal_time

    def process_frame(self, frame):

        height, width = frame.shape[:2]
        line_y = int(height * self.line_position)

        results = self.model.track(
            frame,
            persist=True,
            tracker="bytetrack.yaml",
            classes=list(VEHICLE_CLASSES.keys()),
            conf=self.confidence,
            imgsz=320,
            device="cpu",
            max_det=100,
            verbose=False
        )

        boxes = results[0].boxes

        active_counts = Counter()
        active_vehicles = 0

        if boxes is not None:

            for box in boxes:

                class_id = int(box.cls.item())

                if class_id not in VEHICLE_CLASSES:
                    continue

                vehicle = VEHICLE_CLASSES[class_id]

                x1, y1, x2, y2 = map(
                    int, box.xyxy[0].tolist()
                )

                confidence = float(box.conf.item())

                center_x = (x1 + x2) // 2
                center_y = (y1 + y2) // 2

                active_vehicles += 1
                active_counts[vehicle] += 1

                track_id = None

                if box.id is not None:

                    track_id = int(box.id.item())

                    previous_y = self.previous_positions.get(
                        track_id
                    )

                    if previous_y is not None:

                        crossed_down = (
                            previous_y < line_y <= center_y
                        )

                        crossed_up = (
                            previous_y > line_y >= center_y
                        )

                        if (
                            (crossed_up or crossed_down)
                            and track_id not in self.counted_ids
                        ):

                            self.counted_ids.add(track_id)
                            self.vehicle_counts[vehicle] += 1

                            if crossed_up:
                                self.up_count += 1

                            else:
                                self.down_count += 1

                    self.previous_positions[track_id] = center_y

                color = COLORS[vehicle]

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    color,
                    2
                )

                label = f"{vehicle} {confidence:.2f}"

                if track_id is not None:

                    label = (
                        f"{vehicle} ID:{track_id} "
                        f"{confidence:.2f}"
                    )

                cv2.putText(
                    frame,
                    label,
                    (x1, max(15, y1 - 8)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.45,
                    color,
                    2
                )

                cv2.circle(
                    frame,
                    (center_x, center_y),
                    3,
                    color,
                    -1
                )

        cv2.line(
            frame,
            (0, line_y),
            (width, line_y),
            (0, 255, 255),
            2
        )

        cv2.putText(
            frame,
            "COUNTING LINE",
            (10, max(15, line_y - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 255, 255),
            2
        )

        # Weighted traffic congestion score

        density = sum(
            active_counts[name] * VEHICLE_WEIGHTS[name]
            for name in VEHICLE_WEIGHTS
        )

        self.peak_density = max(
            self.peak_density,
            density
        )

        self.peak_vehicles = max(
            self.peak_vehicles,
            active_vehicles
        )

        status, signal_time = self.traffic_status(
            density
        )

        # Traffic management recommendations

        if status == "HIGH":

            recommendation = (
                "High traffic demand. Consider extending "
                "green signal duration and monitoring queues."
            )

        elif status == "MODERATE":

            recommendation = (
                "Moderate traffic demand. Adjust signal "
                "timing according to traffic conditions."
            )

        else:

            recommendation = (
                "Low traffic demand. Shorter green duration "
                "may be sufficient."
            )

        analytics = {

            "total_vehicles": len(self.counted_ids),

            "active_vehicles": active_vehicles,

            "peak_vehicles": self.peak_vehicles,

            "traffic_status": status,

            "signal_time": signal_time,

            "up_count": self.up_count,

            "down_count": self.down_count,

            "weighted_density": round(density, 2),

            "peak_density": self.peak_density,

            "recommendation": recommendation,

            "vehicle_counts": {
                name: self.vehicle_counts[name]
                for name in VEHICLE_CLASSES.values()
            },

            "active_counts": {
                name: active_counts[name]
                for name in VEHICLE_CLASSES.values()
            }
        }

        return frame, analytics
