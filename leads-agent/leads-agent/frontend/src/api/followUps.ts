/** Follow-ups API calls. */

import client from './client';
import type { ApiResponse, FollowUp, FollowUpCreateRequest } from '../types';

/** Create a follow-up for a lead */
export async function createFollowUp(leadId: number, data: FollowUpCreateRequest): Promise<ApiResponse<FollowUp>> {
  const response = await client.post(`/leads/${leadId}/follow-ups`, data);
  return response.data;
}

/** Get all follow-ups for a lead */
export async function getFollowUps(leadId: number): Promise<ApiResponse<FollowUp[]>> {
  const response = await client.get(`/leads/${leadId}/follow-ups`);
  return response.data;
}

/** Update a follow-up (e.g., mark completed) */
export async function updateFollowUp(
  followUpId: number,
  data: Partial<FollowUp>,
): Promise<ApiResponse<FollowUp>> {
  const response = await client.patch(`/follow-ups/${followUpId}`, data);
  return response.data;
}

/** Delete a follow-up */
export async function deleteFollowUp(followUpId: number): Promise<ApiResponse<null>> {
  const response = await client.delete(`/follow-ups/${followUpId}`);
  return response.data;
}
