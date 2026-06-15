/** Lead store — manages lead search results and lead list state. */

import { create } from 'zustand';
import type { Lead, LeadSearchRequest } from '../types';
import * as leadsApi from '../api/leads';

interface LeadState {
  /** Current list of leads */
  leads: Lead[];
  /** Total count for pagination */
  total: number;
  /** Current page */
  page: number;
  /** Page size */
  pageSize: number;
  /** Loading state */
  loading: boolean;
  /** Error message */
  error: string | null;
  /** Last used search engine (for investigate fallback) */
  lastSearchEngine: string;

  /** Search for leads */
  searchLeads: (params: LeadSearchRequest) => Promise<void>;
  /** Fetch paginated lead list */
  fetchLeads: (page?: number, pageSize?: number, filters?: Record<string, string>) => Promise<void>;
  /** Update a lead */
  updateLead: (id: number, data: Partial<Lead>) => Promise<void>;
  /** Delete a lead */
  deleteLead: (id: number) => Promise<void>;
  /** Clear error */
  clearError: () => void;
}

const useLeadStore = create<LeadState>((set, get) => ({
  leads: [],
  total: 0,
  page: 1,
  pageSize: 20,
  loading: false,
  error: null,
  lastSearchEngine: 'openai',

  searchLeads: async (params: LeadSearchRequest) => {
    set({ loading: true, error: null });
    try {
      const response = await leadsApi.searchLeads(params);
      if (response.code === 0 && response.data) {
        const data = response.data as any;
        set({
          leads: data.items || [],
          total: data.total || 0,
          loading: false,
          lastSearchEngine: params.search_engine || 'openai',
        });
      } else {
        set({ error: response.message, loading: false });
      }
    } catch (err: any) {
      set({ error: err.message || 'Search failed', loading: false });
    }
  },

  fetchLeads: async (page = 1, pageSize = 20, filters = {}) => {
    set({ loading: true, error: null });
    try {
      const response = await leadsApi.getLeads({ page, page_size: pageSize, ...filters });
      if (response.code === 0 && response.data) {
        const data = response.data as any;
        set({
          leads: data.items || [],
          total: data.total || 0,
          page,
          pageSize,
          loading: false,
        });
      } else {
        set({ error: response.message, loading: false });
      }
    } catch (err: any) {
      set({ error: err.message || 'Failed to fetch leads', loading: false });
    }
  },

  updateLead: async (id: number, data: Partial<Lead>) => {
    try {
      const response = await leadsApi.updateLead(id, data);
      if (response.code === 0) {
        const { leads } = get();
        set({
          leads: leads.map((l) => (l.id === id ? { ...l, ...data } : l)),
        });
      }
    } catch (err: any) {
      set({ error: err.message || 'Failed to update lead' });
    }
  },

  deleteLead: async (id: number) => {
    try {
      await leadsApi.deleteLead(id);
      const { leads } = get();
      set({
        leads: leads.filter((l) => l.id !== id),
        total: get().total - 1,
      });
    } catch (err: any) {
      set({ error: err.message || 'Failed to delete lead' });
    }
  },

  clearError: () => set({ error: null }),
}));

export default useLeadStore;
