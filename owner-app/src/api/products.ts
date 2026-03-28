import apiClient from './client';
import type { PaginatedResponse } from './transactions';

export interface Product {
  id: string;
  name: string;
  description?: string;
  unit: string;
  salePrice: number;
  purchasePrice?: number;
  stock: number;
  lowStockThreshold?: number;
  category?: string;
  hsn?: string;
  gstRate?: number;
  isActive: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface ProductFilters {
  search?: string;
  category?: string;
  lowStock?: boolean;
  page?: number;
  limit?: number;
}

export interface ProductCreatePayload {
  name: string;
  description?: string;
  unit: string;
  salePrice: number;
  purchasePrice?: number;
  stock?: number;
  lowStockThreshold?: number;
  category?: string;
  hsn?: string;
  gstRate?: number;
}

/**
 * Fetch paginated products.
 */
export async function fetchProducts(
  filters?: ProductFilters
): Promise<PaginatedResponse<Product>> {
  const { data } = await apiClient.get<PaginatedResponse<Product>>(
    '/api/v1/owner/products',
    { params: filters }
  );
  return data;
}

/**
 * Fetch a single product by ID.
 */
export async function fetchProductById(id: string): Promise<Product> {
  const { data } = await apiClient.get<Product>(
    `/api/v1/owner/products/${id}`
  );
  return data;
}

/**
 * Create a new product.
 */
export async function createProduct(
  payload: ProductCreatePayload
): Promise<Product> {
  const { data } = await apiClient.post<Product>(
    '/api/v1/owner/products',
    payload
  );
  return data;
}

/**
 * Update a product.
 */
export async function updateProduct(
  id: string,
  payload: Partial<ProductCreatePayload>
): Promise<Product> {
  const { data } = await apiClient.put<Product>(
    `/api/v1/owner/products/${id}`,
    payload
  );
  return data;
}

/**
 * Delete a product.
 */
export async function deleteProduct(id: string): Promise<void> {
  await apiClient.delete(`/api/v1/owner/products/${id}`);
}
