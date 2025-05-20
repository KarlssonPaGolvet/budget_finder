// utils/api.ts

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
async function request<T>(
  path: string,
  method: 'GET' | 'POST' | 'PUT' | 'DELETE',
  token?: string,
  body?: Record<string, unknown>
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
  if (!res.ok) throw new Error(result.error || "Request failed");
  return result;
}

// User types
export interface UserData {
  email: string;
  username: string;
  password: string;
}

export interface SignInData {
  email: string;
  password: string;
}

// === AUTH ENDPOINTS ===

/** Registers a new user */
export const createUser = (user: UserData) =>
  request<{ message: string }>('/sign_up', 'POST', undefined, user);

/** Signs a user in */
export const signIn = (user: SignInData) =>
  request<{ data: string; message: string }>('/sign_in', 'POST', undefined, user);

/** Deletes a user session (Signs out) */
export const deleteUser = (token: string) =>
  request<{ message: string }>('/sign_out', 'DELETE', token);

/** Retrieves the email and username of the logged-in user */
export const getUserData = (token: string) =>
  request<{ email: string; username: string }>('/get_user_data', 'GET', token);

/** Updates the current user's username */
export const updateUsername = (token: string, username: string) =>
  request<{ message: string }>('/update_username', 'PUT', token, { username });

/** Updates the user's password given the old and new passwords */
export const updatePassword = (
  token: string,
  new_password: string,
  old_password: string
) =>
  request<{ message: string }>('/update_password', 'PUT', token, {
    new_password,
    old_password,
  });

// === BUDGET ENDPOINTS ===

/** Creates a new budget */
export const createBudget = (token: string, name: string) =>
  request<{ message: string }>('/create_budget', 'POST', token, {
    budget_name: name,
  });

/** Retrieves all budgets owned by the user */
export const getBudgets = (token: string) =>
  request<{ budgets: string[] }>('/get_budgets', 'GET', token);

/** Deletes a budget */
export const deleteBudget = (token: string, name: string) =>
  request<{ message: string }>('/delete_budget', 'DELETE', token, {
    budget_name: name,
  });

// Budget element types
export interface BudgetElement {
  name: string;
  amount: number;
  path: string;
  parent_path: string | null;
  status: 'public' | 'private';
}

// === BUDGET ELEMENT ENDPOINTS ===

/** Retrieves all elements that belong to a given parent category in a budget */
export const getBudgetElementsByParent = (
  token: string | null,
  budget_name: string,
  parent_path: string | null,
  owner_email: string
) =>
  request<{ elements: BudgetElement[] }>(
    '/get_budget_elements_by_parent',
    'POST',
    token || undefined,
    { budget_name, parent_path, owner_email }
  );

/** Creates a new budget element */
export const createBudgetElement = (
  token: string,
  budget_name: string,
  element_name: string,
  amount: number,
  path: string,
  parent_path: string | null
) =>
  request<{ message: string }>('/create_budget_element', 'POST', token, {
    budget_name,
    element_name,
    amount,
    path,
    parent_path,
  });

/** Deletes a budget element */
export const deleteBudgetElement = (
  token: string,
  budget_name: string,
  path: string
) =>
  request<{ message: string }>('/delete_budget_element', 'DELETE', token, {
    budget_name,
    path,
  });

/** Updates the amount for a budget element */
export const updateBudgetElementAmount = (
  token: string,
  budget_name: string,
  path: string,
  new_amount: number
) =>
  request<{ message: string }>('/update_budget_element_amount', 'PUT', token, {
    budget_name,
    path,
    new_amount,
  });

/** Retrieves the amount in a budget element */
export const getBudgetElementAmount = (
  token: string | null,
  budget_name: string,
  path: string,
  owner_email: string
) =>
  request<{ amount: number }>(
    '/get_budget_element_amount',
    'POST',
    token || undefined,
    { budget_name, path, owner_email }
  );

// === KEYWORDS ENDPOINTS ===

/** Replaces the keywords for a budget */
export const replaceKeywords = (
  token: string,
  budget_name: string,
  keywords: string[]
) =>
  request<{ message: string }>('/replace_keywords', 'PUT', token, {
    budget_name,
    keywords,
  });

/** Retrieves the list of keywords for a budget */
export const getKeywords = (
  token: string | null,
  budget_name: string,
  owner_email: string
) =>
  request<{ keywords: string[] }>(
    '/get_keywords',
    'POST',
    token || undefined,
    { budget_name, owner_email }
  );

// === STATUS/VISIBILITY ENDPOINTS ===

/** Updates the status of a budget (public/private) */
export const updateBudgetStatus = (
  token: string,
  budget_name: string,
  status: 'public' | 'private'
) =>
  request<{ message: string }>('/update_budget_status', 'PUT', token, {
    budget_name,
    status,
  });

/** Retrieves the status of a budget */
export const getBudgetStatus = (token: string, budget_name: string) =>
  request<{ status: 'public' | 'private' }>('/get_budget_status', 'POST', token, {
    budget_name,
  });

/** Retrieves the status of a budget element */
export const getBudgetElementStatus = (
  token: string,
  budget_name: string,
  path: string
) =>
  request<{ status: 'public' | 'private' }>('/get_budget_element_status', 'POST', token, {
    budget_name,
    path,
  });

/** Updates the status of a budget element */
export const updateBudgetElementStatus = (
  token: string,
  budget_name: string,
  path: string,
  status: 'public' | 'private'
) =>
  request<{ message: string }>('/update_budget_element_status', 'PUT', token, {
    budget_name,
    path,
    status,
  });

// === INCOME SOURCE ENDPOINTS ===

/** Adds a new income source to a budget element */
export const addIncomeSource = (
  token: string,
  budget_name: string,
  path: string,
  source_name: string,
  amount: number
) =>
  request<{ message: string }>('/add_income_source', 'POST', token, {
    budget_name,
    path,
    source_name,
    amount,
  });

/** Retrieves all income sources for a budget element */
export const getIncomeSources = (
  token: string | null,
  budget_name: string,
  path: string,
  owner_email: string
) =>
  request<{ income_sources: { source_name: string; amount: number }[] }>(
    '/get_income_sources',
    'POST',
    token || undefined,
    { budget_name, path, owner_email }
  );

/** Deletes an income source from a budget element */
export const deleteIncomeSource = (
  token: string,
  budget_name: string,
  path: string,
  source_name: string
) =>
  request<{ message: string }>('/delete_income_source', 'DELETE', token, {
    budget_name,
    path,
    source_name,
  });

export interface SearchBudgetResult {
  name: string;
  owner_email: string;
}

/** Searches public budgets by matching keywords */
export const searchBudgetsByKeywords = (keywords: string[]) =>
  request<{ budgets: SearchBudgetResult[] }>('/search_budgets', 'POST', undefined, {
    keywords,
  });

/** Retrieves the owner email of a public budget */
export const getPublicBudgetOwner = (budget_name: string) =>
  request<{ owner_email: string }>('/public_budget_owner', 'POST', undefined, {
    budget_name,
  });

/** Retrieves public data for a budget element using only the budget name and path */
export const getPublicBudgetData = (
  budget_name: string,
  path: string
) =>
  request<{
    amount: number;
    keywords: string[];
    elements: BudgetElement[];
    income_sources: { source_name: string; amount: number }[];
  }>('/get_public_budget_data', 'POST', undefined, { budget_name, path });

/** Retrieves the owner's email and username of a public budget */
export const getPublicBudgetOwnerUsername = (budget_name: string, owner_email: string) =>
  request<{ email: string; username: string }>(
    '/public_budget_owner_username',
    'POST',
    undefined,
    { budget_name, owner_email }
  );

  /** Updates the last changed timestamp of a budget */
export const updateLastUpdated = (token: string, budget_name: string) =>
  request<{ message: string }>('/update_last_changed', 'PUT', token, {
    budget_name,
  });

/** Submits a review for a public budget */
export const addReview = (
  token: string,
  budget_name: string,
  owner_email: string,
  rating: number,
  text: string
) =>
  request<{ message: string }>('/add_review', 'POST', token, {
    budget_name,
    owner_email,
    rating,
    text,
  });

/** Gets the last changed timestamp of a budget */
export const getLastUpdated = (
  token: string | null,
  budget_name: string,
  owner_email: string
) => {
  const query = new URLSearchParams({
    budget_name,
    owner_email,
  }).toString();

  return request<{ last_updated: string; message: string }>(
    `/get_last_updated?${query}`,
    'GET',
    token || undefined
  );
};

/** Deletes a review if user is the original reviewer */
export const deleteReview = (
  token: string,
  budget_name: string,
  owner_email: string
) =>
  request<{ message: string }>('/delete_review', 'DELETE', token, {
    budget_name,
    owner_email,
  });

/** Gets all reviews for a budget */
export const getReviews = (
  budget_name: string,
  owner_email: string
) => {
  const query = new URLSearchParams({
    budget_name,
    owner_email,
  }).toString();

  return request<{ message: string; reviews: {
    reviewer_email: string;
    timestamp: string;
    rating: number;
    text: string;
  }[] }>(`/get_reviews?${query}`, 'GET');
};

/** Gets current user's review of a budget */
export const getMyReview = (
  token: string | null,
  budget_name: string,
  owner_email: string
) => {
  const query = new URLSearchParams({
    budget_name,
    owner_email,
  }).toString();

  return request<{ message: string; review: {
    reviewer: string;
    timestamp: string;
    rating: number;
    text: string;
  } }>(`/get_review?${query}`, 'GET', token);
};

export const savePublicBudget = (
  token: string,
  budget_name: string,
  owner_email: string
) =>
  request<{ message: string }>('/save_budget', 'POST', token, {
    budget_name,
    owner_email,
  });

export const getSavedBudgets = (token: string) =>
  request<{ saved_budgets: {
    original_owner_email: string;
    original_budget_name: string;
    saved_name: string;
    saved_at: string;
  }[] }>('/get_saved_budgets', 'GET', token);

export const getSavedBudget = (
  token: string,
  original_budget_name: string,
  original_owner_email: string
) => {
  const query = new URLSearchParams({
    original_budget_name,
    original_owner_email,
  }).toString();

  return request<{ snapshot: any }>(`/get_saved_budget?${query}`, 'GET', token);
};

export const deleteSavedBudget = (
  token: string,
  original_budget_name: string,
  original_owner_email: string
) =>
  request<{ message: string }>('/delete_saved_budget', 'DELETE', token, {
    original_budget_name,
    original_owner_email,
  });
