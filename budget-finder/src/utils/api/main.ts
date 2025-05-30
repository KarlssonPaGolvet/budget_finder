// Base API URL
const URL = 'http://localhost:5000/api';

/**
 * Generic HTTP request handler
 * @template T - Expected return type
 * @param path - API route (e.g., '/sign_up')
 * @param method - HTTP method ('GET' | 'POST' | 'PUT' | 'DELETE')
 * @param token - Optional authorization token
 * @param body - Optional request payload
 * @returns Parsed JSON response as type T or throws an error
 */
export async function request<T>(
  path: string,
  method: 'GET' | 'POST' | 'PUT' | 'DELETE',
  token?: string,
  body?: Record<string, any>
): Promise<T> {
  const res = await fetch(`${URL}${path}`, {
    method,
    headers: {
      'Content-Type': 'application/json',
      ...(token && { Authorization: token }),
    },
    ...(body ? { body: JSON.stringify(body) } : {}),
  });

  const result = await res.json();
  if (!res.ok) {
    // Handle token invalidation
    if (res.status === 401 && typeof window !== "undefined" && token) {
      sessionStorage.removeItem('token');
      window.location.href = "/signin"; /// Redirect to sign-in page 
    }

    throw new Error(result.error || "Request failed");
  }
  return result;
}