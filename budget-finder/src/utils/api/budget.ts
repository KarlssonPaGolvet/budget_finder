import { request } from './main';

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
export const getBudgetStatus = (token: string, budget_name: string) => {
  const query = new URLSearchParams({ budget_name }).toString();
  return request<{ status: 'public' | 'private' }>(
    `/get_budget_status?${query}`,
    'GET',
    token
  );
};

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