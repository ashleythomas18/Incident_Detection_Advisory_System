# Proactive Incident Detection & Advisory for EMI Payments

A hackathon demo project that demonstrates proactive incident detection and customer advisory for EMI payment failures.

## 🎯 Problem Statement

Instead of waiting for customers to complain about failed EMI payments, this system:

1. **Detects anomalies** in synthetic transaction streams in real-time
2. **Auto-creates incidents/tickets** when anomalies are detected
3. **Proactively sends WhatsApp-style advisory messages** to affected customers
4. **Auto-resolves tickets** when issues stabilize

## 🏗️ Architecture

### Backend Services (4 Microservices)

1. **Event Simulator** (Port: 3001) - Generates synthetic EMI transactions
2. **Stream Aggregator** (Port: 3002) - Consumes events and performs aggregation
3. **ML Anomaly Service** (Port: 8000) - Isolation Forest anomaly detection
4. **Workflow Engine** (Port: 3003) - Ticket lifecycle management

### Frontend

- **Customer View** - WhatsApp-style chat interface
- **Agent Dashboard** - Real-time monitoring and ticket management
- **Landing Page** - Demo trigger and system explanation

## 🚀 Quick Start

### Prerequisites

- Node.js 16+
- Python 3.8+
- MongoDB (running locally or Docker)

### Backend Setup

```bash
# Install dependencies for all services
cd backend/event-simulator && npm install
cd ../stream-aggregator && npm install
cd ../workflow-engine && npm install
cd ../ml-service && pip install -r requirements.txt

# Start services (in separate terminals)
cd backend/event-simulator && npm run dev
cd backend/stream-aggregator && npm run dev
cd backend/ml-service && python main.py
cd backend/workflow-engine && npm run dev
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### Demo Flow

1. Open http://localhost:3000 (Landing Page)
2. Click "Simulate Anomaly Spike" to trigger demo
3. Watch real-time anomaly detection
4. Check Customer View for WhatsApp advisory
5. Monitor Agent Dashboard for tickets and KPIs

## 📁 Project Structure

```
├── backend/
│   ├── event-simulator/     # WebSocket event generator
│   ├── stream-aggregator/   # Event consumer & ML API caller
│   ├── ml-service/          # FastAPI + Isolation Forest
│   └── workflow-engine/     # Ticket lifecycle + MongoDB
├── frontend/                # Next.js app
│   ├── components/          # Reusable UI components
│   ├── pages/              # App routes
│   └── styles/             # TailwindCSS styles
└── README.md
```

## 🎭 Demo Script

1. **Normal Traffic**: System processes baseline transactions
2. **Anomaly Spike**: Click demo button to simulate failure surge
3. **Detection**: ML service identifies anomaly within 3 minutes
4. **Advisory**: Customer receives proactive WhatsApp message
5. **Ticket Creation**: Workflow engine auto-creates incident ticket
6. **Resolution**: System auto-resolves when issue stabilizes
7. **KPIs Update**: Dashboard shows detection latency and resolution metrics

## 🔧 Configuration

- Modify anomaly thresholds in `backend/ml-service/config.py`
- Adjust demo parameters in `backend/event-simulator/config.js`
- Customize customer data in `backend/workflow-engine/data/customers.json`
