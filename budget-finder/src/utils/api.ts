// lib/api.ts

export interface UserData {
  email: string;
  username: string;
  password: string;
}

export interface signInData {
    email: string;
    password: string;
}

export async function createUser(user: UserData) {
  const res = await fetch('http://localhost:5000/api/sign_up', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(user),
  });

  const result = await res.json();

  if (!res.ok) throw new Error(result.error || 'Request failed');

  return result;
}

export async function signIn(user: signInData) {
    const res = await fetch('http://localhost:5000/api/sign_in', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(user),
    });
  
    const result = await res.json();
  
    if (!res.ok) throw new Error(result.error || 'Request failed');
  
    return result;
}

export const deleteUser = async (token: string) => {
    try {
      const response = await fetch('http://localhost:5000/api/sign_out', {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': token,
        },
      });
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to delete user');
      }
  
      const data = await response.json();
      return data;
    } catch (error) {
      throw new Error(error instanceof Error ? error.message : 'Unknown error');
    }
};

export async function getUserData(token: string) {
    const res = await fetch('http://localhost:5000/api/get_user_data', {
      method: 'GET',
      headers: {
        'Authorization': token,
      },
    });
  
    const result = await res.json();
  
    if (!res.ok) throw new Error(result.error || 'Failed to fetch user data');
  
    return result;
}

export async function updateUsername(token: string, newUsername: string) {
    const res = await fetch('http://localhost:5000/api/update_username', {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': token,  // Pass token in header
      },
      body: JSON.stringify({ username: newUsername }),  // Pass new username in the body
    });
  
    const result = await res.json();
  
    if (!res.ok) throw new Error(result.error || 'Failed to update username');
  
    return result;
}

export async function updatePassword(token: string, newPassword: string, oldPassword: string) {
    const res = await fetch('http://localhost:5000/api/update_password', {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': token,  // Pass token in header
      },
      body: JSON.stringify({ new_password: newPassword, old_password: oldPassword }),  // Pass new username in the body
    });
  
    const result = await res.json();
  
    if (!res.ok) throw new Error(result.error || 'Failed to update username');
  
    return result;
}
  
export async function createBudget(token: string, name: string) {
  const res = await fetch('http://localhost:5000/api/create_budget', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token,
    },
    body: JSON.stringify({ budget_name: name }),
  });

  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Failed to create budget');
  return result;
}

export async function getBudgets(token: string) {
  const res = await fetch('http://localhost:5000/api/get_budgets', {
    method: 'GET',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token,
    },
  });

  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Failed to fetch budgets');
  return result;
}

export async function deleteBudget(token: string, name: string) {
  const res = await fetch('http://localhost:5000/api/delete_budget', {
    method: 'DELETE',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token,
    },
    body: JSON.stringify({ budget_name: name }),
  });

  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Failed to delete budget');
  return result;
}

export interface BudgetElement {
  name: string;
  amount: number;
  parent_name: string | null;
}

export async function getBudgetElementsByParent(
  token: string,
  budget_name: string,
  parent_name: string | null
): Promise<{ elements: BudgetElement[] }> {
  const res = await fetch('http://localhost:5000/api/get_budget_elements_by_parent', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token,
    },
    body: JSON.stringify({ budget_name, parent_name }),
  });

  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Failed to fetch budget elements');

  return result;
}

export interface BudgetElement {
  name: string;
  amount: number;
  parent_name: string | null;
}

export async function createBudgetElement(
  token: string,
  budget_name: string,
  element_name: string,
  amount: number,
  parent_name: string | null
) {
  const res = await fetch('http://localhost:5000/api/create_budget_element', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token,
    },
    body: JSON.stringify({
      budget_name,
      element_name,
      amount,
      parent_name,
    }),
  });

  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Failed to create budget element');
  return result;
}

export async function deleteBudgetElement(
  token: string,
  budget_name: string,
  element_name: string
) {
  try {
    const response = await fetch('http://localhost:5000/api/delete_budget_element', {
      method: 'DELETE',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': token,
      },
      body: JSON.stringify({
        budget_name,
        element_name,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.error || 'Failed to delete budget element');
    }

    const data = await response.json();
    return data;
  } catch (error) {
    throw new Error(error instanceof Error ? error.message : 'Unknown error');
  }
}

export async function updateBudgetElementAmount(token: string, budgetName: string, elementName: string, newAmount: number) {
  const res = await fetch('http://localhost:5000/api/update_budget_element_amount', {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token,  // Pass token in header
    },
    body: JSON.stringify({
      budget_name: budgetName,
      element_name: elementName,
      new_amount: newAmount,
    }),
  });

  const result = await res.json();

  if (!res.ok) throw new Error(result.error || 'Failed to update budget element amount');

  return result;
}

export async function getBudgetElementAmount(
  token: string,
  budget_name: string,
  element_name: string
): Promise<{ amount: number }> {
  const res = await fetch('http://localhost:5000/api/get_budget_element_amount', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token,
    },
    body: JSON.stringify({
      budget_name,
      element_name,
    }),
  });

  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Failed to fetch budget element amount');
  return result;
}

export async function replaceKeywords(
  token: string,
  budget_name: string,
  keywords: string[]
): Promise<{ message: string }> {
  const res = await fetch('http://localhost:5000/api/replace_keywords', {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token,
    },
    body: JSON.stringify({
      budget_name,
      keywords,
    }),
  });

  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Failed to replace keywords');
  return result;
}

export async function getKeywords(
  token: string,
  budget_name: string
): Promise<{ keywords: string[] }> {
  const res = await fetch('http://localhost:5000/api/get_keywords', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token,
    },
    body: JSON.stringify({ budget_name }),
  });

  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Failed to fetch keywords');
  return result;
}

export async function updateBudgetStatus(
  token: string,
  budget_name: string,
  status: 'public' | 'private'
): Promise<{ message: string }> {
  const res = await fetch('http://localhost:5000/api/update_budget_status', {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token,
    },
    body: JSON.stringify({ budget_name, status }),
  });

  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Failed to update budget status');
  return result;
}

export async function getBudgetStatus(
  token: string,
  budget_name: string
): Promise<{ status: 'public' | 'private' }> {
  const res = await fetch('http://localhost:5000/api/get_budget_status', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token,
    },
    body: JSON.stringify({ budget_name }),
  });

  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Failed to fetch budget status');
  return result;
}

export async function getBudgetElementStatus(
  token: string,
  budget_name: string,
  element_name: string
): Promise<{ status: 'private' | 'public' }> {
  const res = await fetch('http://localhost:5000/api/get_budget_element_status', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token,
    },
    body: JSON.stringify({
      budget_name,
      element_name,
    }),
  });

  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Failed to fetch element status');
  return result;
}

export async function updateBudgetElementStatus(
  token: string,
  budget_name: string,
  element_name: string,
  status: 'private' | 'public'
): Promise<{ message: string }> {
  const res = await fetch('http://localhost:5000/api/update_budget_element_status', {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token,
    },
    body: JSON.stringify({
      budget_name,
      element_name,
      status,
    }),
  });

  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Failed to update element status');
  return result;
}
