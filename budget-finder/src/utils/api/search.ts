import { request } from './main';
import { BudgetElement } from './element';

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

/** Retrieves the public budget data */
export const getPublicBudgetData = (
  budget_name: string,
  path: string
) => {
  const query = new URLSearchParams({ budget_name, path }).toString();
  return request<{
    amount: number;
    keywords: string[];
    elements: BudgetElement[];
    income_sources: { source_name: string; amount: number }[];
  }>(`/get_public_budget_data?${query}`, 'GET');
};

/** Retrieves the owner email of a public budget */
export const getPublicBudgetOwner = (budget_name: string) => {
  const query = new URLSearchParams({ budget_name }).toString();
  return request<{ owner_email: string }>(
    `/public_budget_owner?${query}`,
    'GET'
  );
};

/** Retrieves the username of the owner of a public budget */
export const getPublicBudgetOwnerUsername = (
  budget_name: string,
  owner_email: string
) => {
  const query = new URLSearchParams({ budget_name, owner_email }).toString();
  return request<{ email: string; username: string }>(
    `/public_budget_owner_username?${query}`,
    'GET'
  );
};
