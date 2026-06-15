/** Settings API calls. */

import client from './client';
import type { ApiResponse, ProductProfile, ProductProfileRequest } from '../types';

/** Get all product profiles */
export async function getProductProfiles(): Promise<ApiResponse<ProductProfile[]>> {
  const response = await client.get('/settings/product-profile');
  return response.data;
}

/** Create a product profile */
export async function createProductProfile(data: ProductProfileRequest): Promise<ApiResponse<ProductProfile>> {
  const response = await client.post('/settings/product-profile', data);
  return response.data;
}

/** Update a product profile */
export async function updateProductProfile(
  id: number,
  data: ProductProfileRequest,
): Promise<ApiResponse<ProductProfile>> {
  const response = await client.put(`/settings/product-profile/${id}`, data);
  return response.data;
}

/** Delete a product profile */
export async function deleteProductProfile(id: number): Promise<ApiResponse<null>> {
  const response = await client.delete(`/settings/product-profile/${id}`);
  return response.data;
}
