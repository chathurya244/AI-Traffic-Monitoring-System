# AI-Based Intelligent Traffic Monitoring and Management System

An AI-powered traffic monitoring system that integrates computer vision, multi-object tracking, traffic flow analytics, and intelligent signal timing recommendations to support urban traffic management.

## Live Application

- **Live Dashboard:** https://ai-traffic-monitoring-system.streamlit.app/
- **GitHub Repository:** https://github.com/chathurya244/AI-Traffic-Monitoring-System

## Problem Statement

Conventional traffic management systems often rely on fixed signal timings and manual monitoring, which may not adapt effectively to changing traffic conditions.

This project explores an AI-based approach to automated vehicle detection, traffic density estimation, and adaptive signal timing recommendations using video surveillance.

## Key Features

- Live AI-based traffic video analysis
- Vehicle detection using YOLOv8
- Multi-object tracking using ByteTrack
- Vehicle classification and unique tracking IDs
- Automatic vehicle counting using virtual line crossing
- Direction-wise traffic flow analysis
- Weighted traffic density estimation
- Traffic congestion classification
- Adaptive green signal timing recommendations
- Interactive traffic analytics dashboard
- CSV report generation
- Custom traffic video upload

## System Architecture

```text
Traffic Video Input
        |
        v
Frame Extraction and Preprocessing
        |
        v
YOLOv8 Vehicle Detection
        |
        v
ByteTrack Object Tracking
        |
        v
Vehicle Classification and Counting
        |
        v
Traffic Density and Flow Analysis
        |
        v
Signal Timing Recommendation
        |
        v
Interactive Streamlit Dashboard
        |
        v
Traffic Analytics Report
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application development |
| YOLOv8s | Vehicle detection |
| ByteTrack | Multi-object tracking |
| OpenCV | Video processing and visualization |
| Pandas | Traffic data analysis |
| NumPy | Numerical operations |
| Plotly | Interactive visualizations |
| Streamlit | Dashboard development |
| Git and GitHub | Version control |
| Streamlit Community Cloud | Application deployment |

## Methodology

### 1. Vehicle Detection

The YOLOv8 model identifies four major vehicle categories from traffic video frames:

- Cars
- Motorcycles
- Buses
- Trucks

Detected vehicles are visualized using bounding boxes, class labels, confidence scores, and tracking IDs.

### 2. Vehicle Tracking and Counting

ByteTrack maintains unique vehicle identities across consecutive processed frames.

A configurable virtual counting line identifies vehicle crossings and records upward and downward traffic movement while preventing repeated counting of the same tracked vehicle.

### 3. Weighted Traffic Density Estimation

Different vehicle categories are assigned weights to approximate their relative contribution to traffic congestion.

| Vehicle Type | Weight |
|---|---:|
| Motorcycle | 0.5 |
| Car | 1.0 |
| Bus | 3.0 |
| Truck | 3.0 |

The weighted traffic score is calculated as:

**Traffic Score = 0.5 × Motorcycles + Cars + 3 × Buses + 3 × Trucks**

### 4. Traffic Congestion Classification

| Weighted Traffic Score | Traffic Condition |
|---|---|
| 0–5 | Low |
| Above 5–12 | Moderate |
| Above 12 | High |

### 5. Intelligent Signal Recommendation

The system estimates an appropriate green signal duration based on the current weighted traffic score.

**Green Time = min(90, max(15, 15 + 2.5 × Traffic Score))**

The recommended duration ranges between 15 and 90 seconds.

This rule-based approach demonstrates how computer vision outputs can support adaptive traffic management decisions.

## Dashboard Capabilities

The interactive dashboard provides:

- Live annotated traffic surveillance
- Individual vehicle category counts
- Processing FPS
- Traffic congestion indicators
- Recommended green signal duration
- Traffic density visualization
- Direction-wise traffic flow charts
- Vehicles-per-minute estimation
- Detailed traffic analytics reports
- Downloadable CSV data

## Installation and Execution

### Clone the Repository

```bash
git clone https://github.com/chathurya244/AI-Traffic-Monitoring-System.git
cd AI-Traffic-Monitoring-System
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run the Application

```bash
python -m streamlit run app.py
```

Open the local Streamlit URL displayed in the terminal.

## Project Structure

```text
AI-Traffic-Monitoring-System/
├── app.py
├── traffic_engine.py
├── traffic.mp4
├── requirements.txt
├── packages.txt
├── .streamlit/
├── .gitignore
└── README.md
```

## Research Relevance

This project explores the intersection of:

- Artificial Intelligence
- Computer Vision
- Intelligent Transportation Systems
- Smart City Infrastructure
- Traffic Flow Modelling
- Decision Support Systems

It demonstrates how AI-based visual perception can be integrated with traffic analytics to support intelligent urban mobility applications.

## Current Limitations

- Detection accuracy depends on lighting, camera positioning, occlusion, and video quality.
- Processing performance depends on available computational resources.
- Traffic density is estimated using visible vehicle counts rather than physical road occupancy.
- Signal recommendations use a heuristic approach rather than a validated traffic optimization model.
- The system is a research-oriented prototype and does not directly control physical traffic signals.

## Future Research Scope

- Reinforcement learning-based adaptive traffic signal control
- Multi-camera vehicle tracking and intersection monitoring
- Traffic congestion prediction using time-series models
- Emergency vehicle detection and signal prioritization
- Edge AI deployment for roadside surveillance systems
- Integration with IoT-enabled smart traffic infrastructure
- Experimental evaluation using real-world traffic datasets

## Author

**Erra Chathurya Sai**

B.Tech – Computer Science and Systems Engineering

Andhra University College of Engineering
