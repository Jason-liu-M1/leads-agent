/** Companies API calls. */

import client from './client';
import type { ApiResponse, Company, CompanyExport } from '../types';

/** Get company report for a lead */
export async function getCompanyByLead(leadId: number): Promise<ApiResponse<Company>> {
  const response = await client.get(`/leads/${leadId}/company`);
  return response.data;
}

/** Export company report as Markdown */
export async function exportCompanyReport(companyId: number): Promise<ApiResponse<CompanyExport>> {
  const response = await client.get(`/companies/${companyId}/export`);
  return response.data;
}
