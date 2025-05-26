'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Navbar from '@/components/Navbar';
import { 
  signOut, 
  getUserData, 
  updatePassword, 
  updateUsername, 
} from '@/utils/api';

/**
 * ProfilePage displays the user's information and allows the user to update 
 * username, password, or sign out 
 */
export default function ProfilePage() {
  const router = useRouter(); // Router for client-side navigation

  const [token, setToken] = useState<string | null>(null); // User authentication token
  const [email, setEmail] = useState<string | null>(null); // User's email
  const [username, setUsername] = useState<string | null>(null); // User's username
  const [newUsername, setNewUsername] = useState(''); // New username input for updating
  const [newPassword, setNewPassword] = useState(''); // New password input for updating
  const [oldPassword, setOldPassword] = useState(''); // Old password input for authentication

  const [success, setSuccess] = useState<string | null>(null); // Success message after operations
  const [error, setError] = useState<string | null>(null); // Error message for any issues encountered

  // On mount, retrieve token and fetch user data
  useEffect(() => {
    if (typeof window !== 'undefined') {
      const storedToken = sessionStorage.getItem('token'); // Get token from session storage
      setToken(storedToken); 

      if (storedToken) {
        getUserData(storedToken) // Fetch user data using the token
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

  // Function to handle user sign out
  const handleSignOut = async () => {
    setError('');
    setSuccess('');
    if (!token) {
      setError('No user is logged in'); 
      return;
    }

    try {
      await signOut(token); // Call the signOut API function
      sessionStorage.removeItem('token'); // Remove token from session storage
      router.push('/signin'); // Redirect to sign-in
    } catch (err: any) {
      setError(err.message);
      setSuccess(null);
    }
  };

  // Function to handle username update
  const handleChangeUsername = async () => {
    if (!newUsername) {
      setError('Please enter a new username');
      return;
    }

    const token = sessionStorage.getItem('token');
    if (!token) {
      setError('Token is required');
      return;
    }

    try {
      await updateUsername(token, newUsername); // Call the updateUsername API function
      setUsername(newUsername);  // Update local state with new username
      setSuccess('Username updated successfully');
      setNewUsername('');
    } catch (error) {
      setError(error instanceof Error ? error.message : 'An error occurred');
    }
  };

  // Function to handle password update
  const handleChangePassword = async () => {
    setError('');
    setSuccess('');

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

    const token = sessionStorage.getItem('token');
    if (!token) {
      setError('Token is required');
      return;
    }

    try {
      await updatePassword(token, newPassword, oldPassword); // Call the updatePassword API function
      setSuccess('Password updated successfully'); 
      setNewPassword('');
      setOldPassword('');
    } catch (error) {
      setError(error instanceof Error ? error.message : 'An error occurred');
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      {/* Navigation bar */}
      <Navbar />

      {/* Main profile card */}
      <div className="w-full max-w-md mt-10 bg-white p-6 rounded-lg shadow">
        <h2 className="text-2xl text-gray-700 font-bold text-center mb-4">Your Profile</h2>

        {/* Feedback messages */}
        {success && <p className="text-green-600 mb-2 text-center">{success}</p>}
        {error && <p className="text-red-600 mb-2 text-center">{error}</p>}

        {/* Static profile info */}
        <div className="mb-4 text-gray-700">
          <p><strong>Email:</strong> {email}</p>
          <p><strong>Username:</strong> {username}</p>
        </div>

        {/* Change username section */}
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
            onClick={handleChangeUsername}
            className="bg-yellow-400 text-white px-4 py-2 rounded hover:bg-yellow-500"
          >
            Update Username
          </button>
        </div>

        {/* Change password section */}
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
            onClick={handleChangePassword}
            className="bg-yellow-400 text-white px-4 py-2 rounded hover:bg-yellow-500"
          >
            Update Password
          </button>
        </div>

        <hr className="my-4" />

        {/* Sign out button */}
        <button
          onClick={handleSignOut}
          className="bg-red-600 text-white font-semibold py-2 px-6 rounded-lg w-full hover:bg-red-700"
        >
          Sign Out
        </button>
      </div>

      {/* Navigation to My Budgets */}
      <button
        onClick={() => router.push('/budgets')}
        className="bg-gray-400 mt-10 text-white px-16 py-8 rounded hover:bg-yellow-500"
      >
        My Budgets
      </button>
    </div>
  );
}
