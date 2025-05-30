import { request } from './main';

// Budget element interface
// This interface defines the structure of a budget element
export interface BudgetElement {
  name: string;
  amount: number;
  path: string;
  parent_path: string | null;
  status: 'public' | 'private';
}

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

/** Retrieves all budget elements for a given budget */
export const getBudgetElementsByParent = (
  token: string | null,
  budget_name: string,
  parent_path: string | null,
  owner_email: string
) => {
  const query = new URLSearchParams({
    budget_name,
    owner_email,
    parent_path: parent_path || '',
  }).toString();

  return request<{ elements: BudgetElement[] }>(
    `/get_budget_elements_by_parent?${query}`,
    'GET',
    token || undefined
  );
};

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
) => {
  const query = new URLSearchParams({
    budget_name,
    path,
    owner_email,
  }).toString();

  return request<{ amount: number }>(
    `/get_budget_element_amount?${query}`,
    'GET',
    token || undefined
  );
};

/** Retrieves the status of a budget element */
export const getBudgetElementStatus = (
  token: string,
  budget_name: string,
  path: string
) => {
  const query = new URLSearchParams({ budget_name, path }).toString();
  return request<{ status: 'public' | 'private' }>(
    `/get_budget_element_status?${query}`,
    'GET',
    token
  );
};

/** Retrieves the status of a budget element (by email) */
export const getBudgetElementStatusFromEmail = (
  email: string,
  budget_name: string,
  path: string
) => {
  const query = new URLSearchParams({ email, budget_name, path }).toString();
  return request<{ status: 'public' | 'private' }>(
    `/get_budget_element_status_from_email?${query}`,
    'GET'
  );
};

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