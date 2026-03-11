AI Traffic Monitoring and Density Estimation System

Overview

This project implements an AI-based traffic monitoring system using YOLOv8 and OpenCV.
The system detects, tracks, and classifies vehicles from a traffic video and estimates real-time traffic density based on the number of vehicles crossing a defined counting line.

The goal of this project is to demonstrate how computer vision and deep learning can be applied to build intelligent traffic analysis systems for smart cities.

---

Features

- Vehicle detection using YOLOv8
- Vehicle classification (Car, Motorcycle, Bus, Truck)
- Real-time vehicle tracking with unique IDs
- Vehicle counting using a virtual counting line
- Traffic Density Estimation
  - Low Traffic
  - Medium Traffic
  - High Traffic
- Real-time visual display using OpenCV

---

Technologies Used

- Python
- YOLOv8 (Ultralytics)
- OpenCV
- Computer Vision
- Deep Learning

---

Project Structure

AI-Traffic-Monitoring-System
│
├── traffic_analysis.py
├── requirements.txt
├── README.md
├── .gitignore

---

How It Works

1. A traffic video is loaded using OpenCV.
2. YOLOv8 detects vehicles in each frame.
3. Vehicles are tracked using unique IDs.
4. When vehicles cross a predefined line, they are counted.
5. The total number of vehicles determines traffic density:
   - Low Traffic
   - Medium Traffic
   - High Traffic

---

Installation

Clone the repository:

git clone https://github.com/chathurya244/AI-Traffic-Monitoring-System.git

Move into the project folder:

cd AI-Traffic-Monitoring-System

Install required libraries:

pip install ultralytics opencv-python

---

Running the Project

Run the following command:

python traffic_analysis.py

The system will open a window displaying the traffic video with detected vehicles and traffic density information.

---

Example Output

The system displays:

- Bounding boxes around detected vehicles
- Vehicle type labels
- Vehicle count
- Real-time traffic density estimation

---

Future Improvements

- Lane-wise vehicle counting
- Vehicle speed estimation
- Real-time traffic analytics dashboard
- Integration with smart traffic signal systems

---

Author

ERRA CHATHURYA SAI
BTech Student
Developed as part of a Computer Vision / AI project demonstrating practical applications of deep learning in traffic monitoring systems.