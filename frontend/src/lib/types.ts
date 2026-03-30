// ============================================================
// TypeScript interfaces matching backend schemas
// ============================================================

export interface User {
  id: string;
  email: string;
  full_name: string;
  company_name?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Lead {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  company: string;
  title: string;
  phone?: string;
  linkedin_url?: string;
  website?: string;
  industry?: string;
  location?: string;
  status: LeadStatus;
  source: LeadSource;
  tags: string[];
  custom_fields: Record<string, string>;
  research_summary?: string;
  enrichment_data?: Record<string, unknown>;
  owner_id: string;
  created_at: string;
  updated_at: string;
}

export type LeadStatus =
  | "new"
  | "contacted"
  | "engaged"
  | "qualified"
  | "converted"
  | "unsubscribed"
  | "bounced";

export type LeadSource =
  | "csv_import"
  | "manual"
  | "linkedin"
  | "website"
  | "referral"
  | "api";

export interface Campaign {
  id: string;
  name: string;
  description?: string;
  status: CampaignStatus;
  sender_email: string;
  sender_name: string;
  daily_send_limit: number;
  timezone: string;
  send_start_hour: number;
  send_end_hour: number;
  send_days: number[];
  sequence_steps: SequenceStep[];
  lead_ids: string[];
  total_leads: number;
  stats: CampaignStats;
  owner_id: string;
  created_at: string;
  updated_at: string;
}

export type CampaignStatus = "draft" | "active" | "paused" | "completed" | "archived";

export interface SequenceStep {
  id: string;
  campaign_id: string;
  step_number: number;
  delay_days: number;
  subject_a: string;
  subject_b?: string;
  body_a: string;
  body_b?: string;
  is_ab_test: boolean;
  stats?: StepStats;
}

export interface EmailEvent {
  id: string;
  campaign_id: string;
  lead_id: string;
  step_id: string;
  event_type: EmailEventType;
  variant: "a" | "b";
  metadata?: Record<string, unknown>;
  timestamp: string;
}

export type EmailEventType =
  | "sent"
  | "delivered"
  | "opened"
  | "clicked"
  | "replied"
  | "bounced"
  | "unsubscribed"
  | "complained";

export interface CampaignStats {
  total_sent: number;
  total_delivered: number;
  total_opened: number;
  total_clicked: number;
  total_replied: number;
  total_bounced: number;
  total_unsubscribed: number;
  open_rate: number;
  click_rate: number;
  reply_rate: number;
  bounce_rate: number;
}

export interface StepStats {
  step_id: string;
  step_number: number;
  variant_a: VariantStats;
  variant_b?: VariantStats;
}

export interface VariantStats {
  sent: number;
  opened: number;
  clicked: number;
  replied: number;
  bounced: number;
  open_rate: number;
  click_rate: number;
  reply_rate: number;
}

export interface DashboardStats {
  total_leads: number;
  active_campaigns: number;
  emails_sent_today: number;
  avg_open_rate: number;
  leads_change: number;
  campaigns_change: number;
  emails_change: number;
  open_rate_change: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface DailyVolume {
  date: string;
  sent: number;
  opened: number;
  clicked: number;
  replied: number;
}

export interface ActivityItem {
  id: string;
  type: "email_sent" | "email_opened" | "reply_received" | "lead_added" | "campaign_started";
  description: string;
  timestamp: string;
  metadata?: Record<string, string>;
}

export interface ColumnMapping {
  csvColumn: string;
  fieldName: string;
}
