/** Notification store — manages notification state. */

import { create } from 'zustand';
import type { Notification } from '../types';
import * as notificationsApi from '../api/notifications';

interface NotificationState {
  /** Notifications list */
  notifications: Notification[];
  /** Unread count */
  unreadCount: number;
  /** Loading state */
  loading: boolean;
  /** Error message */
  error: string | null;

  /** Fetch notifications */
  fetchNotifications: (page?: number) => Promise<void>;
  /** Fetch unread count */
  fetchUnreadCount: () => Promise<void>;
  /** Mark a notification as read */
  markAsRead: (id: number) => Promise<void>;
  /** Mark all as read */
  markAllAsRead: () => Promise<void>;
  /** Clear error */
  clearError: () => void;
}

const useNotificationStore = create<NotificationState>((set, get) => ({
  notifications: [],
  unreadCount: 0,
  loading: false,
  error: null,

  fetchNotifications: async (page = 1) => {
    set({ loading: true, error: null });
    try {
      const response = await notificationsApi.getNotifications({ page, page_size: 20 });
      if (response.code === 0 && response.data) {
        const data = response.data as any;
        set({
          notifications: data.items || [],
          loading: false,
        });
      } else {
        set({ error: response.message, loading: false });
      }
    } catch (err: any) {
      set({ error: err.message || 'Failed to fetch notifications', loading: false });
    }
  },

  fetchUnreadCount: async () => {
    try {
      const response = await notificationsApi.getUnreadCount();
      if (response.code === 0 && response.data) {
        set({ unreadCount: (response.data as any).count || 0 });
      }
    } catch (err: any) {
      // Silently fail for unread count
      console.error('Failed to fetch unread count:', err);
    }
  },

  markAsRead: async (id: number) => {
    try {
      const response = await notificationsApi.markNotificationRead(id);
      if (response.code === 0) {
        const { notifications, unreadCount } = get();
        set({
          notifications: notifications.map((n) =>
            n.id === id ? { ...n, is_read: true } : n,
          ),
          unreadCount: Math.max(0, unreadCount - 1),
        });
      }
    } catch (err: any) {
      set({ error: err.message || 'Failed to mark as read' });
    }
  },

  markAllAsRead: async () => {
    const { notifications } = get();
    const unreadIds = notifications.filter((n) => !n.is_read).map((n) => n.id);
    for (const id of unreadIds) {
      await get().markAsRead(id);
    }
  },

  clearError: () => set({ error: null }),
}));

export default useNotificationStore;
