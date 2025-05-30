import { request } from './main';

/** Updates the status of a budget as editor */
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

/** Updates the status of a budget element as editor */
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

/** Creates a new budget element as editor */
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

/** Updates the amount of a budget element as editor */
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

/** Deletes a budget element as editor */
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

/** Replaces keywords in a budget, if no previous keywords, adds keywords, as editor */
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

/** Adds an income source to a budget element as editor */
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

/** Deletes an income source from a budget element as editor */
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

/** Updates the last changed timestamp of a budget as editor */
export const updateLastUpdatedAsEditor = (token: string, budget_name: string, owner_email: string) =>
  request<{ message: string }>('/update_last_changed_as_editor', 'PUT', token, {
    budget_name,
    owner_email,
  });