const express = require("express");
const cors = require("cors");
const { v4: uuidv4 } = require("uuid");
const cron = require("node-cron");
const config = require("./config");

const app = express();

// Middleware
app.use(cors());
app.use(express.json());

// In-memory storage for tickets (in production, this would be MongoDB)
let tickets = [];
let ticketCounter = 1;

// Customer advisory messages
let customerAdvisories = [];

// Ticket lifecycle management
class TicketManager {
  constructor() {
    this.tickets = [];
    this.advisories = [];
  }

  createTicket(incidentData) {
    const ticket = {
      ticket_id: `TKT-${String(ticketCounter).padStart(6, "0")}`,
      type: incidentData.type || "EMI_PAYMENT_ANOMALY",
      severity: incidentData.severity || "HIGH",
      status: config.ticketStatuses.AUTO_CREATED,
      description: incidentData.description,
      metrics: incidentData.metrics,
      region: incidentData.region,
      created_at: incidentData.created_at || new Date().toISOString(),
      updated_at: new Date().toISOString(),
      auto_created: incidentData.auto_created || false,
      auto_resolve_attempts: 0,
      resolution_time: null,
      customer_affected: this.getAffectedCustomers(incidentData.region),
      lifecycle_events: [
        {
          timestamp: new Date().toISOString(),
          event: "TICKET_CREATED",
          status: config.ticketStatuses.AUTO_CREATED,
          description: "Anomaly detected, ticket auto-created",
        },
      ],
    };

    this.tickets.push(ticket);
    ticketCounter++;

    // Create customer advisories
    this.createCustomerAdvisories(ticket);

    // Schedule auto-resolution check
    this.scheduleAutoResolutionCheck(ticket);

    if (config.logging.enableTicketLogs) {
      console.log(
        `🎫 Ticket created: ${ticket.ticket_id} - ${ticket.description}`
      );
    }

    return ticket;
  }

  getAffectedCustomers(region) {
    return config.customers.filter((customer) => customer.region === region);
  }

  createCustomerAdvisories(ticket) {
    const template = config.messageTemplates.anomalyDetected;

    ticket.customer_affected.forEach((customer) => {
      const advisory = {
        advisory_id: uuidv4(),
        ticket_id: ticket.ticket_id,
        customer_id: customer.id,
        customer_name: customer.name,
        customer_phone: customer.phone,
        customer_email: customer.email,
        message_title: template.title,
        message_body: template.body
          .replace("{customer_name}", customer.name)
          .replace("{emi_amount}", customer.emi_amount)
          .replace("{emi_due_date}", customer.emi_due_date),
        action_buttons: template.actionButtons,
        status: "SENT",
        created_at: new Date().toISOString(),
        read_at: null,
        responded_at: null,
      };

      this.advisories.push(advisory);

      if (config.logging.enableCustomerLogs) {
        console.log(`📱 Advisory sent to ${customer.name} (${customer.phone})`);
      }
    });
  }

  scheduleAutoResolutionCheck(ticket) {
    // Check if conditions are met for auto-resolution
    setTimeout(() => {
      this.checkAutoResolution(ticket);
    }, config.ticketLifecycle.autoResolveDelay);
  }

  checkAutoResolution(ticket) {
    if (ticket.status !== config.ticketStatuses.AUTO_CREATED) {
      return; // Ticket already processed
    }

    // Simulate checking if issue is resolved
    const isResolved = this.simulateIssueResolution(ticket);

    if (isResolved) {
      this.autoResolveTicket(ticket);
    } else {
      this.escalateTicket(ticket);
    }
  }

  simulateIssueResolution(ticket) {
    // Simulate resolution based on metrics
    const metrics = ticket.metrics;

    if (
      metrics.failure_rate < config.autoResolutionRules.failureRateThreshold &&
      metrics.avg_latency < config.autoResolutionRules.latencyThreshold
    ) {
      return true;
    }

    return false;
  }

  autoResolveTicket(ticket) {
    ticket.status = config.ticketStatuses.AUTO_RESOLVED;
    ticket.updated_at = new Date().toISOString();
    ticket.resolution_time = new Date().toISOString();

    ticket.lifecycle_events.push({
      timestamp: new Date().toISOString(),
      event: "TICKET_AUTO_RESOLVED",
      status: config.ticketStatuses.AUTO_RESOLVED,
      description: "Issue resolved automatically",
    });

    // Send resolution advisory to customers
    this.sendResolutionAdvisories(ticket);

    if (config.logging.enableTicketLogs) {
      console.log(`✅ Ticket auto-resolved: ${ticket.ticket_id}`);
    }
  }

  escalateTicket(ticket) {
    if (
      ticket.auto_resolve_attempts >=
      config.ticketLifecycle.maxAutoResolveAttempts
    ) {
      ticket.status = config.ticketStatuses.AGENT_REVIEW;
      ticket.updated_at = new Date().toISOString();

      ticket.lifecycle_events.push({
        timestamp: new Date().toISOString(),
        event: "TICKET_ESCALATED",
        status: config.ticketStatuses.AGENT_REVIEW,
        description: "Escalated to agent review after auto-resolution attempts",
      });

      // Send escalation advisory to customers
      this.sendEscalationAdvisories(ticket);

      if (config.logging.enableTicketLogs) {
        console.log(`⚠️ Ticket escalated: ${ticket.ticket_id}`);
      }
    } else {
      // Retry auto-resolution
      ticket.auto_resolve_attempts++;
      this.scheduleAutoResolutionCheck(ticket);
    }
  }

  sendResolutionAdvisories(ticket) {
    const template = config.messageTemplates.issueResolved;

    ticket.customer_affected.forEach((customer) => {
      const advisory = {
        advisory_id: uuidv4(),
        ticket_id: ticket.ticket_id,
        customer_id: customer.id,
        customer_name: customer.name,
        customer_phone: customer.phone,
        customer_email: customer.email,
        message_title: template.title,
        message_body: template.body.replace(
          "{emi_amount}",
          customer.emi_amount
        ),
        action_buttons: template.actionButtons,
        status: "SENT",
        created_at: new Date().toISOString(),
        read_at: null,
        responded_at: null,
      };

      this.advisories.push(advisory);
    });
  }

  sendEscalationAdvisories(ticket) {
    const template = config.messageTemplates.escalation;

    ticket.customer_affected.forEach((customer) => {
      const advisory = {
        advisory_id: uuidv4(),
        ticket_id: ticket.ticket_id,
        customer_id: customer.id,
        customer_name: customer.name,
        customer_phone: customer.phone,
        customer_email: customer.email,
        message_title: template.title,
        message_body: template.body.replace("{ticket_id}", ticket.ticket_id),
        action_buttons: template.actionButtons,
        status: "SENT",
        created_at: new Date().toISOString(),
        read_at: null,
        responded_at: null,
      };

      this.advisories.push(advisory);
    });
  }

  getAllTickets() {
    return this.tickets;
  }

  getTicketById(ticketId) {
    return this.tickets.find((t) => t.ticket_id === ticketId);
  }

  getAllAdvisories() {
    return this.advisories;
  }

  getAdvisoriesByCustomer(customerId) {
    return this.advisories.filter((a) => a.customer_id === customerId);
  }

  getTicketStats() {
    const total = this.tickets.length;
    const autoCreated = this.tickets.filter((t) => t.auto_created).length;
    const autoResolved = this.tickets.filter(
      (t) => t.status === config.ticketStatuses.AUTO_RESOLVED
    ).length;
    const agentReview = this.tickets.filter(
      (t) => t.status === config.ticketStatuses.AGENT_REVIEW
    ).length;

    return {
      total_tickets: total,
      auto_created: autoCreated,
      auto_resolved: autoResolved,
      agent_review: agentReview,
      auto_resolution_rate:
        total > 0 ? ((autoResolved / total) * 100).toFixed(1) : 0,
      complaints_deflected:
        total > 0 ? ((autoResolved / total) * 100).toFixed(1) : 0,
    };
  }
}

// Initialize ticket manager
const ticketManager = new TicketManager();

// API endpoints
app.get("/health", (req, res) => {
  res.json({
    status: "healthy",
    service: "Workflow Engine",
    port: config.port,
    total_tickets: ticketManager.getAllTickets().length,
    total_advisories: ticketManager.getAllAdvisories().length,
    timestamp: new Date().toISOString(),
  });
});

// Create ticket endpoint
app.post("/api/tickets", (req, res) => {
  try {
    const ticket = ticketManager.createTicket(req.body);
    res.status(201).json({
      message: "Ticket created successfully",
      ticket_id: ticket.ticket_id,
      ticket: ticket,
    });
  } catch (error) {
    res.status(500).json({
      error: "Failed to create ticket",
      message: error.message,
    });
  }
});

// Get all tickets
app.get("/api/tickets", (req, res) => {
  try {
    const tickets = ticketManager.getAllTickets();
    res.json({
      tickets: tickets,
      total: tickets.length,
    });
  } catch (error) {
    res.status(500).json({
      error: "Failed to fetch tickets",
      message: error.message,
    });
  }
});

// Get ticket by ID
app.get("/api/tickets/:ticketId", (req, res) => {
  try {
    const ticket = ticketManager.getTicketById(req.params.ticketId);
    if (!ticket) {
      return res.status(404).json({
        error: "Ticket not found",
      });
    }
    res.json(ticket);
  } catch (error) {
    res.status(500).json({
      error: "Failed to fetch ticket",
      message: error.message,
    });
  }
});

// Get all advisories
app.get("/api/advisories", (req, res) => {
  try {
    const advisories = ticketManager.getAllAdvisories();
    res.json({
      advisories: advisories,
      total: advisories.length,
    });
  } catch (error) {
    res.status(500).json({
      error: "Failed to fetch advisories",
      message: error.message,
    });
  }
});

// Get advisories by customer
app.get("/api/advisories/customer/:customerId", (req, res) => {
  try {
    const advisories = ticketManager.getAdvisoriesByCustomer(
      req.params.customerId
    );
    res.json({
      advisories: advisories,
      total: advisories.length,
    });
  } catch (error) {
    res.status(500).json({
      error: "Failed to fetch customer advisories",
      message: error.message,
    });
  }
});

// Get ticket statistics
app.get("/api/stats", (req, res) => {
  try {
    const stats = ticketManager.getTicketStats();
    res.json(stats);
  } catch (error) {
    res.status(500).json({
      error: "Failed to fetch statistics",
      message: error.message,
    });
  }
});

// Get all customers
app.get("/api/customers", (req, res) => {
  try {
    res.json({
      customers: config.customers,
      total: config.customers.length,
    });
  } catch (error) {
    res.status(500).json({
      error: "Failed to fetch customers",
      message: error.message,
    });
  }
});

// Simulate ticket lifecycle updates
app.post("/api/simulate/update-tickets", (req, res) => {
  try {
    // Simulate updating all active tickets
    const activeTickets = ticketManager
      .getAllTickets()
      .filter((t) => t.status === config.ticketStatuses.AUTO_CREATED);

    activeTickets.forEach((ticket) => {
      ticketManager.checkAutoResolution(ticket);
    });

    res.json({
      message: "Ticket lifecycle simulation completed",
      tickets_updated: activeTickets.length,
    });
  } catch (error) {
    res.status(500).json({
      error: "Failed to simulate ticket updates",
      message: error.message,
    });
  }
});

// Start the server
app.listen(config.port, () => {
  console.log(`🚀 Workflow Engine running on port ${config.port}`);
  console.log(`🎫 Ticket management system initialized`);
  console.log(`📱 Customer advisory system ready`);
  console.log(`⚙️ Auto-resolution rules configured`);
});

// Graceful shutdown
process.on("SIGINT", () => {
  console.log("\n🛑 Shutting down Workflow Engine...");
  process.exit(0);
});
