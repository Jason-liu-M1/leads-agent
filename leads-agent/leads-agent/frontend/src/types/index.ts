/** TypeScript type definitions for the Foreign Trade Agent application. */

/** Unified API response format */
export interface ApiResponse<T> {
  code: number;
  data: T;
  message: string;
}

/** Paginated response */
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

/** Lead/Customer status */
export type LeadStatus = 'pending' | 'investigated' | 'contacted' | 'negotiating' | 'closed_won' | 'closed_lost';

/** Lead entity */
export interface Lead {
  id: number;
  company_name: string;
  website: string | null;
  country: string | null;
  industry: string | null;
  source_url: string | null;
  linkedin_url: string | null;
  status: LeadStatus;
  contact_email: string | null;
  contact_name: string | null;
  created_at: string;
  updated_at: string;
}

/** Lead search request */
export interface LeadSearchRequest {
  country?: string;
  industry?: string;
  keywords?: string;
  source?: string;
  search_engine?: string; // 'bing' | 'google' | 'openai' | 'gemini' | 'auto'
}

/** Company background report */
export interface Company {
  id: number;
  lead_id: number;
  overview: string | null;
  products: string | null;
  scale: string | null;
  headquarters: string | null;
  founded_year: string | null;
  key_contacts: string | null;
  raw_report: string | null;
  scraped_at: string | null;
}

/** Company export response */
export interface CompanyExport {
  markdown: string;
  company_name: string;
}

/** Email draft */
export interface EmailDraft {
  id: number;
  lead_id: number;
  product_profile_id: number | null;
  subject: string | null;
  body: string;
  tone: string;
  template_name: string | null;
  created_at: string;
}

/** Generate email request */
export interface GenerateEmailRequest {
  product_profile_id?: number;
  tone?: string;
  custom_instructions?: string;
  engine?: string; // 'openai' | 'gemini'
}

/** Follow-up record */
export interface FollowUp {
  id: number;
  lead_id: number;
  scheduled_at: string;
  note: string | null;
  is_completed: boolean;
  completed_at: string | null;
  created_at: string;
}

/** Follow-up create request */
export interface FollowUpCreateRequest {
  scheduled_at: string;
  note?: string;
}

/** Notification */
export interface Notification {
  id: number;
  lead_id: number | null;
  follow_up_id: number | null;
  message: string;
  is_read: boolean;
  created_at: string;
}

/** Unread count response */
export interface UnreadCount {
  count: number;
}

/** Product profile */
export interface ProductProfile {
  id: number;
  company_name: string;
  description: string | null;
  main_products: string | null;
  advantages: string | null;
  target_markets: string | null;
  is_default: boolean;
  created_at: string;
  updated_at: string;
}

/** Product profile create/update request */
export interface ProductProfileRequest {
  company_name?: string;
  description?: string;
  main_products?: string;
  advantages?: string;
  target_markets?: string;
  is_default?: boolean;
}
