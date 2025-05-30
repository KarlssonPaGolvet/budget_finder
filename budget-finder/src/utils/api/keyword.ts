import { request } from './main';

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
) => {
  const query = new URLSearchParams({
    budget_name,
    owner_email,
  }).toString();

  return request<{ keywords: string[] }>(
    `/get_keywords?${query}`,
    'GET',
    token || undefined
  );
};

