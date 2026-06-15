/** Email drafts API calls. */

import client from './client';
import type { ApiResponse, EmailDraft, GenerateEmailRequest } from '../types';

/** Generate a cold email for a lead */
export async function generateEmail(leadId: number, data: GenerateEmailRequest): Promise<ApiResponse<EmailDraft>> {
  const response = await client.post(`/leads/${leadId}/generate-email`, data);
  return response.data;
}

/** Get all email drafts for a lead */
export async function getEmailDrafts(leadId: number): Promise<ApiResponse<EmailDraft[]>> {
  const response = await client.get(`/leads/${leadId}/email-drafts`);
  return response.data;
}

/** Get a specific email draft */
export async function getEmailDraft(draftId: number): Promise<ApiResponse<EmailDraft>> {
  const response = await client.get(`/email-drafts/${draftId}`);
  return response.data;
}

/** Update an email draft */
export async function updateEmailDraft(draftId: number, data: Partial<EmailDraft>): Promise<ApiResponse<EmailDraft>> {
  const response = await client.put(`/email-drafts/${draftId}`, data);
  return response.data;
}

/** Delete an email draft */
export async function deleteEmailDraft(draftId: number): Promise<ApiResponse<null>> {
  const response = await client.delete(`/email-drafts/${draftId}`);
  return response.data;
}
