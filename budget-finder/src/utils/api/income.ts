import { request } from './main';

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
) => {
  const query = new URLSearchParams({
    budget_name,
    path,
    owner_email,
  }).toString();

  return request<{ income_sources: { source_name: string; amount: number }[] }>(
    `/get_income_sources?${query}`,
    'GET',
    token || undefined
  );
};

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