/** CRM store — manages customer list and status transitions. */

import { create } from 'zustand';
import type { Lead } from '../types';
import * as crmApi from '../api/crm';

interface CrmState {
  /** Customer list */
  customers: Lead[];
  /** Total count */
  total: number;
  /** Current page */
  page: number;
  /** Page size */
  pageSize: number;
  /** Status filter */
  statusFilter: string | null;
  /** Loading state */
  loading: boolean;
  /** Error message */
  error: string | null;

  /** Fetch customer list */
  fetchCustomers: (page?: number, pageSize?: number) => Promise<void>;
  /** Set status filter and reload */
  setStatusFilter: (status: string | null) => void;
  /** Update customer status */
  updateCustomerStatus: (leadId: number, status: string) => Promise<void>;
  /** Clear error */
  clearError: () => void;
}

const useCrmStore = create<CrmState>((set, get) => ({
  customers: [],
  total: 0,
  page: 1,
  pageSize: 20,
  statusFilter: null,
  loading: false,
  error: null,

  fetchCustomers: async (page = 1, pageSize = 20) => {
    set({ loading: true, error: null });
    try {
      const { statusFilter } = get();
      const response = await crmApi.getCustomers({
        page,
        page_size: pageSize,
        status: statusFilter || undefined,
      });
      if (response.code === 0 && response.data) {
        const data = response.data as any;
        set({
          customers: data.items || [],
          total: data.total || 0,
          page,
          pageSize,
          loading: false,
        });
      } else {
        set({ error: response.message, loading: false });
      }
    } catch (err: any) {
      set({ error: err.message || 'Failed to fetch customers', loading: false });
    }
  },

  setStatusFilter: (status: string | null) => {
    set({ statusFilter: status });
    get().fetchCustomers(1, get().pageSize);
  },

  updateCustomerStatus: async (leadId: number, status: string) => {
    try {
      const response = await crmApi.updateCustomerStatus(leadId, status);
      if (response.code === 0) {
        const { customers } = get();
        set({
          customers: customers.map((c) =>
            c.id === leadId ? { ...c, status: status as any } : c,
          ),
        });
      }
    } catch (err: any) {
      set({ error: err.message || 'Failed to update status' });
    }
  },

  clearError: () => set({ error: null }),
}));

export default useCrmStore;
