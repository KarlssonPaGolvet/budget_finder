import { request } from './main';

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