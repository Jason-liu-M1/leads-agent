/** Leads API calls. */

import client from './client';
import type { ApiResponse, Lead, LeadSearchRequest, PaginatedResponse } from '../types';

/** Search for potential customers */
export async function searchLeads(params: LeadSearchRequest): Promise<ApiResponse<PaginatedResponse<Lead>>> {
  const response = await client.post('/leads/search', params);
  return response.data;
}

/** Get paginated list of leads */
export async function getLeads(params?: {
  page?: number;
  page_size?: number;
  status?: string;
  country?: string;
  industry?: string;
}): Promise<ApiResponse<PaginatedResponse<Lead>>> {
  const response = await client.get('/leads', { params });
  return response.data;
}

/** Get a specific lead by ID */
export async function getLead(id: number): Promise<ApiResponse<Lead>> {
  const response = await client.get(`/leads/${id}`);
  return response.data;
}

/** Update a lead */
export async function updateLead(id: number, data: Partial<Lead>): Promise<ApiResponse<Lead>> {
  const response = await client.patch(`/leads/${id}`, data);
  return response.data;
}

/** Delete a lead */
export async function deleteLead(id: number): Promise<ApiResponse<null>> {
  const response = await client.delete(`/leads/${id}`);
  return response.data;
}

/** Trigger investigation for a lead */
export async function investigateLead(id: number, engine?: string): Promise<ApiResponse<Lead>> {
  const response = await client.post(`/leads/${id}/investigate`, null, {
    params: engine ? { engine } : undefined,
  });
  return response.data;
}
