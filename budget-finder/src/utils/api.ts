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
      const response = await fetch('http://localhost:5000/api/delete', {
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
  