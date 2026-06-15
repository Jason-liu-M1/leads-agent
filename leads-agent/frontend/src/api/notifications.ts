/** Notifications API calls. */

import client from './client';
import type { ApiResponse, Notification, UnreadCount, PaginatedResponse } from '../types';

/** Get notifications list */
export async function getNotifications(params?: {
  is_read?: boolean;
  page?: number;
  page_size?: number;
}): Promise<ApiResponse<PaginatedResponse<Notification>>> {
  const response = await client.get('/notifications', { params });
  return response.data;
}

/** Mark a notification as read */
export async function markNotificationRead(notificationId: number): Promise<ApiResponse<Notification>> {
  const response = await client.patch(`/notifications/${notificationId}/read`);
  return response.data;
}

/** Get unread notification count */
export async function getUnreadCount(): Promise<ApiResponse<UnreadCount>> {
  const response = await client.get('/notifications/unread-count');
  return response.data;
}
