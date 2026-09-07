// TypeScript basics for customer-facing AI engineering.
//
// This file is intentionally dependency-free. Read it as a typed reference or
// compile it in your own TypeScript setup.

const SEVERITIES = ["low", "medium", "high", "critical"] as const;
type Severity = (typeof SEVERITIES)[number];
type RiskLevel = "low" | "medium" | "high";

interface SupportTicket {
  id: string;
  customer: string;
  severity: Severity;
  subject: string;
  body: string;
  tags: string[];
  arr?: number;
}

interface Citation {
  documentId: string;
  title: string;
  quote: string;
}

type AiAnswer =
  | {
      kind: "answered";
      ticketId: string;
      confidence: number;
      response: string;
      citations: Citation[];
    }
  | {
      kind: "escalated";
      ticketId: string;
      reason: string;
      riskLevel: RiskLevel;
    };

type ApiResult<T> =
  | { ok: true; data: T }
  | { ok: false; error: string; retryable: boolean };

interface ToolCall {
  name: "search_docs" | "create_ticket" | "summarize_account";
  arguments: Record<string, unknown>;
  requiresApproval: boolean;
}

function isHighSeverity(ticket: SupportTicket): boolean {
  return ticket.severity === "high" || ticket.severity === "critical";
}

function renderAnswer(answer: AiAnswer): string {
  switch (answer.kind) {
    case "answered":
      return `${answer.response} (${answer.citations.length} citations)`;
    case "escalated":
      return `Escalated: ${answer.reason}`;
  }
}

function groupBy<T, K extends string | number>(items: T[], keyFn: (item: T) => K): Record<K, T[]> {
  return items.reduce(
    (groups, item) => {
      const key = keyFn(item);
      groups[key] = groups[key] ?? [];
      groups[key].push(item);
      return groups;
    },
    {} as Record<K, T[]>,
  );
}

function isSeverity(value: unknown): value is Severity {
  return SEVERITIES.includes(value as Severity);
}

function parseUnknownTicket(value: unknown): ApiResult<SupportTicket> {
  if (typeof value !== "object" || value === null) {
    return { ok: false, error: "ticket must be an object", retryable: false };
  }

  const candidate = value as Record<string, unknown>;
  const missing = ["id", "customer", "severity"].filter((field) => !candidate[field]);
  if (missing.length > 0) {
    return {
      ok: false,
      error: `ticket missing required fields: ${missing.join(", ")}`,
      retryable: false,
    };
  }

  if (typeof candidate.id !== "string" || typeof candidate.customer !== "string") {
    return { ok: false, error: "ticket id and customer must be strings", retryable: false };
  }

  if (!isSeverity(candidate.severity)) {
    return {
      ok: false,
      error: `invalid severity ${JSON.stringify(candidate.severity)}; expected ${SEVERITIES.join(", ")}`,
      retryable: false,
    };
  }

  const rawTags = candidate.tags ?? [];
  if (!Array.isArray(rawTags) || rawTags.some((tag) => typeof tag !== "string")) {
    return { ok: false, error: "tags must be an array of strings", retryable: false };
  }

  const arr = candidate.arr;
  if (arr !== undefined && (typeof arr !== "number" || !Number.isFinite(arr))) {
    return { ok: false, error: "arr must be a finite number", retryable: false };
  }

  return {
    ok: true,
    data: {
      id: candidate.id,
      customer: candidate.customer,
      severity: candidate.severity,
      subject: typeof candidate.subject === "string" ? candidate.subject : "",
      body: typeof candidate.body === "string" ? candidate.body : "",
      tags: rawTags as string[],
      arr,
    },
  };
}

function shouldRequireHumanApproval(call: ToolCall): boolean {
  return call.requiresApproval || call.name === "create_ticket";
}

const demoTicket: SupportTicket = {
  id: "T-100",
  customer: "Acme Corp",
  severity: "critical",
  subject: "Salesforce sync outage",
  body: "All records stopped syncing after token rotation.",
  tags: ["integration", "vip"],
  arr: 750000,
};

const demoAnswer: AiAnswer = isHighSeverity(demoTicket)
  ? {
      kind: "escalated",
      ticketId: demoTicket.id,
      reason: "critical customer impact",
      riskLevel: "high",
    }
  : {
      kind: "answered",
      ticketId: demoTicket.id,
      confidence: 0.82,
      response: "Please check the connector status and OAuth token rotation logs.",
      citations: [],
    };

renderAnswer(demoAnswer);
groupBy([demoTicket], (ticket) => ticket.customer);
parseUnknownTicket(demoTicket);
shouldRequireHumanApproval({
  name: "create_ticket",
  arguments: { customer: demoTicket.customer },
  requiresApproval: true,
});

