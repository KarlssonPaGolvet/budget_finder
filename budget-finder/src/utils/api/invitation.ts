import { request } from './main';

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
) => {
  const query = new URLSearchParams({ budget_name }).toString();
  return request<{ viewers: string[] }>(
    `/get_viewers?${query}`,
    'GET',
    token
  );
};

/** Gets all editors of a budget */
export const getEditorsForBudget = (
  token: string,
  budget_name: string
) => {
  const query = new URLSearchParams({ budget_name }).toString();
  return request<{ editors: string[] }>(
    `/get_editors?${query}`,
    'GET',
    token
  );
};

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