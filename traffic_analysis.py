from ultralytics import YOLO
import cv2

# Load YOLO model
model = YOLO("yolov8s.pt")

cap = cv2.VideoCapture("traffic.mp4")

line_y = 300
counted_ids = set()

frame_count = 0
skip_frames = 2

# store last detections for smooth display
last_boxes = []
last_ids = []
last_classes = []

vehicle_classes = {
    2: "Car",
    3: "Motorcycle",
    5: "Bus",
    7: "Truck"
}

counts = {
    "Car": 0,
    "Motorcycle": 0,
    "Bus": 0,
    "Truck": 0
}

while True:

    ret, frame = cap.read()
    if not ret:
        break

    frame_count += 1

    # Run YOLO detection every few frames
    if frame_count % skip_frames == 0:

        results = model.track(
            frame,
            persist=True,
            conf=0.35,
            tracker="bytetrack.yaml",
            verbose=False
        )

        boxes = results[0].boxes

        if boxes.id is not None:
            last_boxes = boxes.xyxy
            last_ids = boxes.id
            last_classes = boxes.cls

    # Draw stored detections
    for box, track_id, cls in zip(last_boxes, last_ids, last_classes):

        class_id = int(cls)

        if class_id in vehicle_classes:

            x1, y1, x2, y2 = map(int, box)

            center_y = int((y1 + y2) / 2)

            vehicle_type = vehicle_classes[class_id]

            cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)

            label = f"{vehicle_type} ID:{int(track_id)}"

            cv2.putText(frame,label,(x1,y1-10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,(0,255,255),2)

            # Count vehicles
            if center_y > line_y and int(track_id) not in counted_ids:

                counts[vehicle_type] += 1
                counted_ids.add(int(track_id))

    # Draw counting line
    cv2.line(frame,(0,line_y),(frame.shape[1],line_y),(0,0,255),3)

    # Display vehicle counts
    y = 40

    for vehicle,count in counts.items():

        text = f"{vehicle}: {count}"

        cv2.putText(frame,text,(20,y),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,(255,0,0),2)

        y += 35

    total = sum(counts.values())

    cv2.putText(frame,f"Total: {total}",
                (20,y+10),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,(0,0,255),3)

    # 🚦 Traffic Density Estimation
    if total < 10:
        density = "LOW TRAFFIC"
        color = (0,255,0)

    elif total < 20:
        density = "MEDIUM TRAFFIC"
        color = (0,255,255)

    else:
        density = "HIGH TRAFFIC"
        color = (0,0,255)

    cv2.putText(frame,
                f"Traffic Density: {density}",
                (20,y+50),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,color,3)

    cv2.imshow("Traffic Analysis",frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()