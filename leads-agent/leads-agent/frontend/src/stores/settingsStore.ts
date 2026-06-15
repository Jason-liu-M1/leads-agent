/** Settings store — manages product profile state. */

import { create } from 'zustand';
import type { ProductProfile, ProductProfileRequest } from '../types';
import * as settingsApi from '../api/settings';

interface SettingsState {
  /** Product profiles list */
  profiles: ProductProfile[];
  /** Loading state */
  loading: boolean;
  /** Error message */
  error: string | null;

  /** Fetch all product profiles */
  fetchProfiles: () => Promise<void>;
  /** Create a product profile */
  createProfile: (data: ProductProfileRequest) => Promise<void>;
  /** Update a product profile */
  updateProfile: (id: number, data: ProductProfileRequest) => Promise<void>;
  /** Delete a product profile */
  deleteProfile: (id: number) => Promise<void>;
  /** Clear error */
  clearError: () => void;
}

const useSettingsStore = create<SettingsState>((set, get) => ({
  profiles: [],
  loading: false,
  error: null,

  fetchProfiles: async () => {
    set({ loading: true, error: null });
    try {
      const response = await settingsApi.getProductProfiles();
      if (response.code === 0 && response.data) {
        set({
          profiles: response.data as any,
          loading: false,
        });
      } else {
        set({ error: response.message, loading: false });
      }
    } catch (err: any) {
      set({ error: err.message || 'Failed to fetch profiles', loading: false });
    }
  },

  createProfile: async (data: ProductProfileRequest) => {
    set({ loading: true, error: null });
    try {
      const response = await settingsApi.createProductProfile(data);
      if (response.code === 0) {
        await get().fetchProfiles();
      } else {
        set({ error: response.message, loading: false });
      }
    } catch (err: any) {
      set({ error: err.message || 'Failed to create profile', loading: false });
    }
  },

  updateProfile: async (id: number, data: ProductProfileRequest) => {
    set({ loading: true, error: null });
    try {
      const response = await settingsApi.updateProductProfile(id, data);
      if (response.code === 0) {
        await get().fetchProfiles();
      } else {
        set({ error: response.message, loading: false });
      }
    } catch (err: any) {
      set({ error: err.message || 'Failed to update profile', loading: false });
    }
  },

  deleteProfile: async (id: number) => {
    try {
      await settingsApi.deleteProductProfile(id);
      const { profiles } = get();
      set({ profiles: profiles.filter((p) => p.id !== id) });
    } catch (err: any) {
      set({ error: err.message || 'Failed to delete profile' });
    }
  },

  clearError: () => set({ error: null }),
}));

export default useSettingsStore;
