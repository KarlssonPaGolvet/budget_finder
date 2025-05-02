'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import NavbarSignedIn from '@/components/NavbarSignedIn';
import { deleteUser, getUserData, updatePassword, updateUsername } from '@/utils/api'; 

export default function ProfilePage() {
  const router = useRouter();
  const [token, setToken] = useState<string | null>(null);
  const [email, setEmail] = useState<string | null>(null);
  const [username, setUsername] = useState<string | null>(null);
  const [newUsername, setNewUsername] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [oldPassword, setOldPassword] = useState('');
  const [success, setSuccess] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (typeof window !== 'undefined') {
      const storedToken = localStorage.getItem('token');
      setToken(storedToken);
  
      if (storedToken) {
        getUserData(storedToken)
          .then((userData) => {
            setEmail(userData.email);
            setUsername(userData.username);
          })
          .catch((err) => {
            console.error('Failed to fetch user data:', err);
            setError('Failed to load user data');
          });
      }
    }
  }, []);

  const signOut = async () => {
    setError(''); // Clear any previous error messages
    setSuccess(''); // Clear any previous success messages
    if (!token) {
      setError('No user is logged in');
      return;
    }

    try {
      const result = await deleteUser(token);
      localStorage.removeItem('token');

      router.push('/signin');
    } catch (err: any) {
      setError(err.message);
      setSuccess(null);
    }
  };

  const changeUsername = async () => {
    if (!newUsername) {
      setError('Please enter a new username');
      return;
    }
  
    const token = localStorage.getItem('token');  // Retrieve the token from localStorage
    if (!token) {
      setError('Token is required');
      return;
    }
  
    try {
      // Call the updateUsername API function
      const result = await updateUsername(token, newUsername);
  
      // Update the local state and localStorage with the new username
      localStorage.setItem('userName', newUsername);
      setSuccess('Username updated successfully');
      setNewUsername('');
    } catch (error) {
      setError(error instanceof Error ? error.message : 'An error occurred');
    }
  };

  const changePassword = async () => {
    setError(''); // Clear any previous error messages
    setSuccess(''); // Clear any previous success messages
    if (!newPassword || !oldPassword) {
      setError('Please enter both old and new passwords');
      return;
    }
    if (newPassword === oldPassword) {
      setError('New Password cannot be the same as Old Password');
      return;
    }
    if (newPassword.length < 2) {
      setError('Password must be at least 2 characters long');
      return;
    }
  
    const token = localStorage.getItem('token');  
    if (!token) {
      setError('Token is required');
      return;
    }
  
    try {
      // Call the updatePassword API function
      const result = await updatePassword(token, newPassword, oldPassword);
      setSuccess('Password updated successfully');
      setNewPassword('');
      setOldPassword('');
    } catch (error) {
      setError(error instanceof Error ? error.message : 'An error occurred');
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      <NavbarSignedIn />

      <div className="w-full max-w-md mt-10 bg-white p-6 rounded-lg shadow">
        <h2 className="text-2xl text-gray-700 font-bold text-center mb-4">Your Profile</h2>

        {success && <p className="text-green-600 mb-2 text-center">{success}</p>}
        {error && <p className="text-red-600 mb-2 text-center">{error}</p>}

        <div className="mb-4 text-gray-700">
          <p><strong>Email:</strong> {email}</p>
          <p><strong>Username:</strong> {username}</p>
        </div>

        {/* Change username */}
        <div className="mb-4">
          <label className="block text-gray-700 font-medium mb-1">Change Username</label>
          <input
            type="text"
            value={newUsername}
            onChange={(e) => setNewUsername(e.target.value)}
            className="w-full px-4 py-2 border border-gray-700 rounded-md mb-2 text-gray-700"
            placeholder="New username"
          />
          <button
            onClick={changeUsername}
            className="bg-yellow-400 text-white px-4 py-2 rounded hover:bg-yellow-500"
          >
            Update Username
          </button>
        </div>

        {/* Change password */}
        <div className="mb-6">
          <label className="block text-gray-700 font-medium mb-1">Change Password</label>
          <input
            type="password"
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            className="w-full px-4 py-2 border border-gray-700 rounded-md mb-2 text-gray-700"
            placeholder="New password"
          />
          <input
            type="password"
            value={oldPassword}
            onChange={(e) => setOldPassword(e.target.value)}
            className="w-full px-4 py-2 border border-gray-700 rounded-md mb-2 text-gray-700"
            placeholder="Old password"
          />
          <button
            onClick={changePassword}
            className="bg-yellow-400 text-white px-4 py-2 rounded hover:bg-yellow-500"
          >
            Update Password
          </button>
        </div>

        <hr className="my-4" />

        <button
          onClick={signOut}
          className="bg-red-600 text-white font-semibold py-2 px-6 rounded-lg w-full hover:bg-red-700"
        >
          Sign Out
        </button>
      </div>
      <button
        onClick={() => router.push('/budgets')} // <- Navigate to /budgets
        className="bg-gray-400 mt-10 text-white px-16 py-8 rounded hover:bg-yellow-500"
      >
        My Budgets
      </button>

    </div>
  );
}
