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

export async function createUserIfNotExists(user: UserData) {
  const res = await fetch('http://localhost:5000/api/sign_up', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(user),
  });

  const result = await res.json();

  if (!res.ok) throw new Error(result.error || 'Request failed');

  return result;
}

export async function signInIfUserExist(user: signInData) {
    const res = await fetch('http://localhost:5000/api/sign_in', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(user),
    });
  
    const result = await res.json();
  
    if (!res.ok) throw new Error(result.error || 'Request failed');
  
    return result;
}

export const deleteUser = async (email: string) => {
    try {
      const response = await fetch('http://localhost:5000/api/delete', {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email }),
      });
      console.log("hej");
      if (!response.ok) {
        console.log("hej");
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to delete user');
      }
  
      const data = await response.json();
      return data;
    } catch (error) {
      throw new Error(error instanceof Error ? error.message : 'Unknown error');
    }
};