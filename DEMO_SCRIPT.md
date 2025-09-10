# 🎭 Proactive Incident Detection Demo Script

## 🚀 Quick Start (10-15 minutes)

### Step 1: Install Dependencies

```bash
# Install all backend and frontend dependencies
npm run install:all
```

### Step 2: Start All Services

```bash
# Start all services in one command
npm run demo
```

**OR** start services individually in separate terminals:

**Terminal 1 - Event Simulator:**

```bash
cd backend/event-simulator
npm run dev
```

**Terminal 2 - Stream Aggregator:**

```bash
cd backend/stream-aggregator
npm run dev
```

**Terminal 3 - ML Service:**

```bash
cd backend/ml-service
python main.py
```

**Terminal 4 - Workflow Engine:**

```bash
cd backend/workflow-engine
npm run dev
```

**Terminal 5 - Frontend:**

```bash
cd frontend
npm run dev
```

### Step 3: Access the Demo

- **Landing Page**: http://localhost:3000
- **Customer View**: http://localhost:3000/customer
- **Agent Dashboard**: http://localhost:3000/agent

## 🎬 Demo Flow

### Phase 1: Normal Operation (2-3 minutes)

1. **Open Landing Page** (http://localhost:3000)
2. **Observe System Status**:
   - Event Simulator generating normal transactions
   - Stream Aggregator processing events
   - ML Service scoring with low anomaly scores
   - No tickets created yet

### Phase 2: Trigger Anomaly (1 minute)

1. **Click "🚀 Simulate Anomaly Spike"** button
2. **Watch Real-time Changes**:
   - Event Simulator increases failure rates
   - Stream Aggregator detects pattern changes
   - ML Service scores spike above threshold
   - Workflow Engine auto-creates incident ticket

### Phase 3: Customer Advisory (2-3 minutes)

1. **Switch to Customer View** (http://localhost:3000/customer)
2. **Select Different Customers** to see advisory messages
3. **Observe WhatsApp-style Interface**:
   - Proactive notification about EMI payment issues
   - Action buttons for customer response
   - Real-time message updates

### Phase 4: Agent Dashboard Monitoring (3-4 minutes)

1. **Open Agent Dashboard** (http://localhost:3000/agent)
2. **Monitor Real-time KPIs**:
   - Total tickets created
   - Auto-resolution rate
   - Complaints deflected percentage
   - Current anomaly score
3. **Watch Anomaly Chart** update in real-time
4. **Review Ticket Table** showing incident lifecycle

### Phase 5: Auto-Resolution (2-3 minutes)

1. **Observe Ticket Status Changes**:
   - AUTO_CREATED → AUTO_RESOLVED
   - Customer receives resolution message
   - KPIs update automatically
2. **System Returns to Normal**:
   - Anomaly scores decrease
   - Failure rates normalize
   - Demo cycle resets

## 📊 Key Metrics to Watch

### Detection Latency

- **Target**: <3 minutes from anomaly to ticket creation
- **Demo**: Watch real-time detection in Agent Dashboard

### Auto-Resolution Rate

- **Target**: High percentage of tickets resolved automatically
- **Demo**: Monitor KPI card updates

### Complaints Deflected

- **Target**: Proactive customer notification before complaints
- **Demo**: Customer View shows advisory messages

### Real-time Monitoring

- **Target**: Continuous anomaly scoring and alerting
- **Demo**: Live chart updates every 3 seconds

## 🔍 What Happens Behind the Scenes

### 1. Event Simulator (Port 3001)

- Generates synthetic EMI transactions every 2 seconds
- Simulates normal traffic (85% success, 10% failure, 5% pending)
- **Anomaly Mode**: Rapid events with 60% failure rate

### 2. Stream Aggregator (Port 3002)

- Consumes events via WebSocket
- Performs 30-second sliding window aggregation
- Calculates failure rate, latency, error entropy
- Calls ML Service for anomaly scoring

### 3. ML Anomaly Service (Port 8000)

- Isolation Forest model trained on synthetic baseline data
- Scores aggregation data (0-1 scale)
- Threshold: 0.7 triggers incident creation
- Fallback to rule-based detection if ML fails

### 4. Workflow Engine (Port 3003)

- Auto-creates incident tickets when anomalies detected
- Generates customer advisory messages
- Manages ticket lifecycle (AUTO_CREATED → AUTO_RESOLVED)
- Simulates auto-resolution after 30 seconds

## 🎯 Demo Highlights

### **Proactive vs Reactive**

- **Before**: Customers discover issues when checking accounts
- **After**: System notifies customers before they notice problems

### **Real-time Detection**

- Continuous monitoring of transaction streams
- ML-powered anomaly detection
- Automatic incident creation

### **Customer Experience**

- WhatsApp-style advisory messages
- Proactive communication
- Action buttons for customer engagement

### **Operational Efficiency**

- Auto-created tickets reduce manual work
- Auto-resolution handles common issues
- Real-time dashboard for monitoring

## 🚨 Troubleshooting

### Service Connection Issues

```bash
# Check if all services are running
curl http://localhost:3001/health  # Event Simulator
curl http://localhost:3002/health  # Stream Aggregator
curl http://localhost:8000/health  # ML Service
curl http://localhost:3003/health  # Workflow Engine
```

### Frontend Issues

```bash
# Clear Next.js cache
cd frontend
rm -rf .next
npm run dev
```

### ML Service Issues

```bash
# Check Python dependencies
cd backend/ml-service
pip install -r requirements.txt
```

## 🎉 Demo Success Indicators

✅ **Event Simulator**: Generating transactions with status updates  
✅ **Stream Aggregator**: Connected to Event Simulator WebSocket  
✅ **ML Service**: Model trained and responding to scoring requests  
✅ **Workflow Engine**: Creating tickets and customer advisories  
✅ **Frontend**: Real-time updates across all views  
✅ **Customer Advisory**: WhatsApp-style messages appearing  
✅ **Auto-Resolution**: Tickets transitioning through lifecycle

## 🔄 Running Multiple Demos

The system automatically resets after each demo cycle:

1. **Normal Traffic** (10 events)
2. **Anomaly Spike** (30 seconds)
3. **Recovery Period** (15 seconds)
4. **Reset** for next demo

You can trigger multiple demos by clicking the "Simulate Anomaly Spike" button again after each cycle completes.

---

**🎯 Demo Goal**: Demonstrate how proactive incident detection transforms customer experience from reactive complaints to proactive solutions, reducing support workload and improving customer satisfaction.
