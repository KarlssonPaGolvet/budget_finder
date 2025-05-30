import { request } from './main';

// Interfaces for user data and sign-in data
// These interfaces define the structure of the data being sent to the API
export interface UserData {
  email: string;
  username: string;
  password: string;
}

export interface SignInData {
  email: string;
  password: string;
}

/** Registers a new user */
export const createUser = (user: UserData) =>
  request<{ message: string }>('/sign_up', 'POST', undefined, user);

/** Signs a user in */
export const signIn = (user: SignInData) =>
  request<{ data: string; message: string }>('/sign_in', 'POST', undefined, user);

/** Signs a user out */
export const signOut = (token: string) =>
  request<{ message: string }>('/sign_out', 'DELETE', token);