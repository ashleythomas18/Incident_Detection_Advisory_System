module.exports = {
  // Server Configuration
  port: 3003,

  // Ticket Lifecycle Configuration
  ticketLifecycle: {
    autoResolveDelay: 30000, // 30 seconds before auto-resolving
    maxAutoResolveAttempts: 3,
    escalationDelay: 60000, // 1 minute before escalating to agent review
  },

  // Customer Data for Realistic Demo
  customers: [
    {
      id: "CUST001",
      name: "Sita Devi",
      region: "South",
      phone: "+91-98765-43210",
      email: "sita.devi@email.com",
      emi_amount: 2500,
      emi_due_date: "15th of month",
    },
    {
      id: "CUST002",
      name: "Rajesh Kumar",
      region: "North",
      phone: "+91-98765-43211",
      email: "rajesh.kumar@email.com",
      emi_amount: 3200,
      emi_due_date: "20th of month",
    },
    {
      id: "CUST003",
      name: "Priya Sharma",
      region: "East",
      phone: "+91-98765-43212",
      email: "priya.sharma@email.com",
      emi_amount: 1800,
      emi_due_date: "10th of month",
    },
    {
      id: "CUST004",
      name: "Amit Patel",
      region: "West",
      phone: "+91-98765-43213",
      email: "amit.patel@email.com",
      emi_amount: 4500,
      emi_due_date: "25th of month",
    },
    {
      id: "CUST005",
      name: "Lakshmi Iyer",
      region: "South",
      phone: "+91-98765-43212",
      email: "lakshmi.iyer@email.com",
      emi_amount: 2800,
      emi_due_date: "18th of month",
    },
    {
      id: "CUST006",
      name: "Vikram Singh",
      region: "North",
      phone: "+91-98765-43215",
      email: "vikram.singh@email.com",
      emi_amount: 3800,
      emi_due_date: "22nd of month",
    },
    {
      id: "CUST007",
      name: "Anjali Reddy",
      region: "South",
      phone: "+91-98765-43216",
      email: "anjali.reddy@email.com",
      emi_amount: 2100,
      emi_due_date: "12th of month",
    },
    {
      id: "CUST008",
      name: "Deepak Verma",
      region: "Central",
      phone: "+91-98765-43217",
      email: "deepak.verma@email.com",
      emi_amount: 3500,
      emi_due_date: "28th of month",
    },
  ],

  // WhatsApp Message Templates
  messageTemplates: {
    anomalyDetected: {
      title: "🚨 EMI Payment Issue Detected",
      body: "Hi {customer_name}, we've detected an issue with your EMI payment of ₹{emi_amount} due on {emi_due_date}. Our system is working to resolve this automatically. You don't need to take any action.",
      actionButtons: ["Check Status", "Retry Payment", "Contact Support"],
    },
    issueResolved: {
      title: "✅ Issue Resolved",
      body: "Great news! The EMI payment issue has been resolved automatically. Your payment of ₹{emi_amount} has been processed successfully. Thank you for your patience.",
      actionButtons: ["View Receipt", "Payment History"],
    },
    escalation: {
      title: "⚠️ Issue Under Review",
      body: "Your EMI payment issue is being reviewed by our support team. We'll contact you within 2 hours with an update. Reference: {ticket_id}",
      actionButtons: ["Check Status", "Contact Support"],
    },
  },

  // Ticket Statuses
  ticketStatuses: {
    AUTO_CREATED: "AUTO_CREATED",
    AUTO_RESOLVED: "AUTO_RESOLVED",
    AGENT_REVIEW: "AGENT_REVIEW",
    ESCALATED: "ESCALATED",
    CLOSED: "CLOSED",
  },

  // Ticket Severity Levels
  severityLevels: {
    LOW: "LOW",
    MEDIUM: "MEDIUM",
    HIGH: "HIGH",
    CRITICAL: "CRITICAL",
  },

  // Auto-resolution Rules
  autoResolutionRules: {
    failureRateThreshold: 0.3, // Auto-resolve if failure rate drops below 30%
    latencyThreshold: 2000, // Auto-resolve if latency drops below 2s
    stabilityDuration: 15000, // Wait 15 seconds of stability before auto-resolving
  },

  // Logging Configuration
  logging: {
    level: "info",
    enableTicketLogs: true,
    enableCustomerLogs: true,
  },
};
