/** CRM API calls. */

import client from './client';
import type { ApiResponse, Lead, PaginatedResponse } from '../types';

/** Get customer list with optional status filter */
export async function getCustomers(params?: {
  status?: string;
  page?: number;
  page_size?: number;
}): Promise<ApiResponse<PaginatedResponse<Lead>>> {
  const response = await client.get('/crm/customers', { params });
  return response.data;
}

/** Update a customer's status */
export async function updateCustomerStatus(leadId: number, status: string): Promise<ApiResponse<Lead>> {
  const response = await client.patch(`/crm/customers/${leadId}/status`, { status });
  return response.data;
}
