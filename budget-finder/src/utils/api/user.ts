import { request } from './main';

export const getUserData = (token: string) =>
  request<{ email: string; username: string }>('/get_user_data', 'GET', token);

/** Updates the user's username */
export const updateUsername = (token: string, username: string) =>
  request<{ message: string }>('/update_username', 'PUT', token, { username });

/** Updates the user's password */
export const updatePassword = (
  token: string,
  new_password: string,
  old_password: string
) =>
  request<{ message: string }>('/update_password', 'PUT', token, {
    new_password,
    old_password,
  });