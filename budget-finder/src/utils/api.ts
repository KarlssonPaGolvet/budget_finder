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

// Interfaces for user data and sign-in data
// These interfaces define the structure of the data being sent to the API
export interface UserData {
  email: string;
  username: string;
  password: string;
}

export interface SignInData {
  email: string;
  password: string;
}

// === USER ENDPOINTS ===

/** Registers a new user */
export const createUser = (user: UserData) =>
  request<{ message: string }>('/sign_up', 'POST', undefined, user);

/** Signs a user in */
export const signIn = (user: SignInData) =>
  request<{ data: string; message: string }>('/sign_in', 'POST', undefined, user);

/** Signs a user out */
export const signOut = (token: string) =>
  request<{ message: string }>('/sign_out', 'DELETE', token);

/** Retrieves the current user's data */
export const getUserData = (token: string) =>
  request<{ email: string; username: string }>('/get_user_data', 'GET', token);

/** Updates the user's username */
export const updateUsername = (token: string, username: string) =>
  request<{ message: string }>('/update_username', 'PUT', token, { username });

/** Updates the user's password */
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

/** Retrieves all budgets for the current user */
export const getBudgets = (token: string) =>
  request<{ budgets: string[] }>('/get_budgets', 'GET', token);

/** Deletes a budget */
export const deleteBudget = (token: string, name: string) =>
  request<{ message: string }>('/delete_budget', 'DELETE', token, {
    budget_name: name,
  });

/** Updates the last changed timestamp of a budget */
export const updateLastUpdated = (token: string, budget_name: string) =>
  request<{ message: string }>('/update_last_changed', 'PUT', token, {
    budget_name,
  });

/** Retrieves the last updated timestamp of a budget */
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

// === BUDGET ELEMENT ENDPOINTS ===

// Budget element interface
// This interface defines the structure of a budget element
export interface BudgetElement {
  name: string;
  amount: number;
  path: string;
  parent_path: string | null;
  status: 'public' | 'private';
}

/** Retrieves all budget elements for a given budget */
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

/** Updates the amount of a budget element */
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

/** Retrieves the amount of a budget element */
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

// === KEYWORD ENDPOINTS ===

/** Replaces keywords in a budget, if no previous keywords, adds keywords */
export const replaceKeywords = (
  token: string,
  budget_name: string,
  keywords: string[]
) =>
  request<{ message: string }>('/replace_keywords', 'PUT', token, {
    budget_name,
    keywords,
  });

/** Retrieves all keywords for a budget */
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

// === BUDGET STATUS ENDPOINTS ===

/** Updates the status of a budget */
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

/** Retrieves the status of a budget element */
export const getBudgetElementStatusFromEmail = (
  email: string,
  budget_name: string,
  path: string
) =>
  request<{ status: 'public' | 'private' }>('/get_budget_element_status_from_email', 'POST', undefined, {
    email,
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

/** Adds an income source to a budget element */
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

// === SEARCH ENDPOINT ===

export interface SearchBudgetResult {
  name: string;
  owner_email: string;
  last_updated: string;
}

/** Searches for budgets by keywords */
export const searchBudgetsByKeywords = (keywords: string[]) =>
  request<{ budgets: SearchBudgetResult[] }>('/search_budgets', 'POST', undefined, {
    keywords,
  });

// === PUBLIC BUDGET DISPLAY ENDPOINTS ===

/** Retrieves the owner email of a public budget */
export const getPublicBudgetOwner = (budget_name: string) =>
  request<{ owner_email: string }>('/public_budget_owner', 'POST', undefined, {
    budget_name,
  });

/** Retrieves the username of the owner of a public budget */
export const getPublicBudgetOwnerUsername = (budget_name: string, owner_email: string) =>
  request<{ email: string; username: string }>(
    '/public_budget_owner_username',
    'POST',
    undefined,
    { budget_name, owner_email }
  );

/** Retrieves the public budget data */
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

// === PUBLIC BUDGET REVIEW ENDPOINTS ===

/** Adds a review to a public budget */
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

/** Deletes a review from a public budget */
export const deleteReview = (
  token: string,
  budget_name: string,
  owner_email: string
) =>
  request<{ message: string }>('/delete_review', 'DELETE', token, {
    budget_name,
    owner_email,
  });

/** Retrieves all reviews for a public budget */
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

/** Retrieves the current user's review for a public budget */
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

/** Retrieves the average rating of a public budget */
export const getAverageRating = (
  budget_name: string,
  owner_email: string
) => {
  const query = new URLSearchParams({ budget_name, owner_email }).toString();
  return request<{ average_rating: number }>(`/get_average_rating?${query}`, 'GET');
};

// === SAVE BUDGET ENDPOINTS ===

/** Saves a public budget */
export const savePublicBudget = (
  token: string,
  budget_name: string,
  owner_email: string
) =>
  request<{ message: string }>('/save_budget', 'POST', token, {
    budget_name,
    owner_email,
  });

/** Retrieves all saved budgets for the current user */
export const getSavedBudgets = (token: string) =>
  request<{ saved_budgets: {
    original_owner_email: string;
    original_budget_name: string;
    saved_name: string;
    saved_at: string;
  }[] }>('/get_saved_budgets', 'GET', token);

/** Retrieves a specific saved budget */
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

/** Deletes a saved budget */
export const deleteSavedBudget = (
  token: string,
  original_budget_name: string,
  original_owner_email: string
) =>
  request<{ message: string }>('/delete_saved_budget', 'DELETE', token, {
    original_budget_name,
    original_owner_email,
  });

/** Saves a new budget from a snapshot */
export const saveFromSnapshot = (
  token: string,
  new_name: string,
  snapshot: {
    budget_name: string;
    amount: number;
    keywords: string[];
    elements: {
      name: string;
      amount: number;
      path: string;
      parent_path: string | null;
      status: 'public' | 'private';
    }[];
    income_sources: {
      path: string;
      source_name: string;
      amount: number;
    }[];
  }
) =>
  request<{ message: string }>('/save_from_snapshot', 'POST', token, {
    new_name,
    snapshot,
  });

// === VIEWER AND EDITOR ENDPOINTS ===

/** Adds a viewer to a budget */
export const addViewer = (
  token: string,
  budget_name: string,
  viewer_email: string
) =>
  request<{ message: string }>('/add_viewer', 'POST', token, {
    budget_name,
    viewer_email,
  });

/** Adds an editor to a budget */
export const addEditor = (
  token: string,
  budget_name: string,
  editor_email: string
) =>
  request<{ message: string }>('/add_editor', 'POST', token, {
    budget_name,
    editor_email,
  });

/** Gets all budgets the user is a viewer of */
export const getViewerBudgets = (token: string) =>
  request<{ budgets: [string, string][] }>('/get_budgets_for_viewer', 'GET', token);

/** Gets all budgets the user is an editor of */
export const getEditorBudgets = (token: string) =>
  request<{ budgets: [string, string][] }>('/get_budgets_for_editor', 'GET', token);

/** Gets all viewers of a budget */
export const getViewersForBudget = (
  token: string,
  budget_name: string
) =>
  request<{ viewers: string[] }>('/get_viewers', 'POST', token, {
    budget_name,
  });

/** Gets all editors of a budget */
export const getEditorsForBudget = (
  token: string,
  budget_name: string
) =>
  request<{ editors: string[] }>('/get_editors', 'POST', token, {
    budget_name,
  });

/** Removes a viewer from a budget */
export const deleteViewer = (
  token: string,
  budget_name: string,
  viewer_email: string
) =>
  request<{ message: string }>('/delete_viewer', 'DELETE', token, {
    budget_name,
    viewer_email,
  });

/** Removes an editor from a budget */
export const deleteEditor = (
  token: string,
  budget_name: string,
  editor_email: string
) =>
  request<{ message: string }>('/delete_editor', 'DELETE', token, {
    budget_name,
    editor_email,
  });

/** Removes the user from the viewers of a budget */
export const leaveAsViewer = (
  token: string,
  budget_name: string,
  owner_email: string
) =>
  request<{ message: string }>('/leave_viewer', 'DELETE', token, {
    budget_name,
    owner_email,
  });

/** Removes the user from the editors of a budget */
export const leaveAsEditor = (
  token: string,
  budget_name: string,
  owner_email: string
) =>
  request<{ message: string }>('/leave_editor', 'DELETE', token, {
    budget_name,
    owner_email,
  });

// === EDITOR ENDPOINTS ===

export const updateBudgetStatusAsEditor = (
  token: string,
  budget_name: string,
  owner_email: string,
  status: 'public' | 'private'
) =>
  request<{ message: string }>('/update_budget_status_as_editor', 'PUT', token, {
    budget_name,
    owner_email,
    status,
  });

export const updateBudgetElementStatusAsEditor = (
  token: string,
  budget_name: string,
  owner_email: string,
  path: string,
  status: 'public' | 'private'
) =>
  request<{ message: string }>('/update_budget_element_status_as_editor', 'PUT', token, {
    budget_name,
    owner_email,
    path,
    status,
  });

export const createBudgetElementAsEditor = (
  token: string,
  budget_name: string,
  owner_email: string,
  element_name: string,
  amount: number,
  path: string,
  parent_path: string | null
) =>
  request<{ message: string }>('/create_budget_element_as_editor', 'POST', token, {
    budget_name,
    owner_email,
    element_name,
    amount,
    path,
    parent_path,
  });

export const updateBudgetElementAmountAsEditor = (
  token: string,
  budget_name: string,
  owner_email: string,
  path: string,
  new_amount: number
) =>
  request<{ message: string }>('/update_budget_element_amount_as_editor', 'PUT', token, {
    budget_name,
    owner_email,
    path,
    new_amount,
  });

export const deleteBudgetElementAsEditor = (
  token: string,
  budget_name: string,
  owner_email: string,
  path: string
) =>
  request<{ message: string }>('/delete_budget_element_as_editor', 'DELETE', token, {
    budget_name,
    owner_email,
    path,
  });

export const replaceKeywordsAsEditor = (
  token: string,
  budget_name: string,
  owner_email: string,
  keywords: string[]
) =>
  request<{ message: string }>('/replace_keywords_as_editor', 'PUT', token, {
    budget_name,
    owner_email,
    keywords,
  });

export const addIncomeSourceAsEditor = (
  token: string,
  budget_name: string,
  owner_email: string,
  path: string,
  source_name: string,
  amount: number
) =>
  request<{ message: string }>('/add_income_source_as_editor', 'POST', token, {
    budget_name,
    owner_email,
    path,
    source_name,
    amount,
  });

export const deleteIncomeSourceAsEditor = (
  token: string,
  budget_name: string,
  owner_email: string,
  path: string,
  source_name: string
) =>
  request<{ message: string }>('/delete_income_source_as_editor', 'DELETE', token, {
    budget_name,
    owner_email,
    path,
    source_name,
  });

export const updateLastUpdatedAsEditor = (token: string, budget_name: string, owner_email: string) =>
  request<{ message: string }>('/update_last_changed_as_editor', 'PUT', token, {
    budget_name,
    owner_email,
  });