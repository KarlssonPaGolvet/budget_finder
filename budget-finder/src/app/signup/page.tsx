"use client"; // Enables client-side features like useState and form handling

import React, { useState } from 'react';
import Navbar from '@/components/Navbar';
import { createUser } from '@/utils/api';

// SignUpPage handles user registration with client-side validation and backend interaction
export default function SignUpPage() {
  // Form input states
  const [email, setEmail] = useState('');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [repeatPassword, setRepeatPassword] = useState('');

  // Feedback message states
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  // Handles form submission
  const submit = async (e: React.FormEvent) => {
    e.preventDefault();

    // Client-side validation
    if (password !== repeatPassword) {
      setError('Passwords must be identical');
      setSuccess('');
      return;
    } else if (password.length < 2) {
      setError('Password must be at least 2 characters long');
      setSuccess('');
      return;
    }

    setError('');

    try {
      // Send user data to backend
      const result = await createUser({ email, username, password });
      console.log(result.message);
      setSuccess(result.message);
      setError('');
    } catch (err: any) {
      console.error('Signup failed:', err);
      setError(err.message);
      setSuccess('');
    }
  };

  return (
    <main className="min-h-screen flex flex-col bg-gray-50">
      {/* Global navigation bar */}
      <Navbar />

      {/* Centered sign-up form section */}
      <section className="flex-1 flex flex-col items-center justify-center px-4">
        {/* Page title with shadow styling */}
        <h1
          className="text-4xl font-bold text-yellow-400 mb-6"
          style={{
            textShadow:
              "1px 1px 0 black, -1px -1px 0 black, 1px -1px 0 black, -1px 1px 0 black, 0px 1px 0 black, 1px 0px 0 black, 0px -1px 0 black, -1px 0px 0 black"
          }}
        >
          Create an Account
        </h1>

        {/* Sign-up form with styled inputs and validation */}
        <form className="w-full max-w-sm bg-white p-8 rounded-lg shadow-md" onSubmit={submit}>
          {/* Email Field */}
          <div className="mb-2">
            <label htmlFor="email" className="block text-gray-700 font-medium mb-2">Email</label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 text-gray-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-yellow-400"
              placeholder="you@example.com"
              required
            />
          </div>

          {/* Username Field */}
          <div className="mb-2">
            <label htmlFor="username" className="block text-gray-700 font-medium mb-2">Username</label>
            <input
              id="username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 text-gray-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-yellow-400"
              placeholder="Name"
              required
            />
          </div>

          {/* Password Field */}
          <div className="mb-2">
            <label htmlFor="password" className="block text-gray-700 font-medium mb-2">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 text-gray-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-yellow-400"
              placeholder="••••••••"
              required
            />
          </div>

          {/* Repeat Password Field */}
          <div className="mb-6">
            <label htmlFor="repeat_password" className="block text-gray-700 font-medium mb-2">Repeat Password</label>
            <input
              id="repeat_password"
              type="password"
              value={repeatPassword}
              onChange={(e) => setRepeatPassword(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 text-gray-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-yellow-400"
              placeholder="••••••••"
              required
            />
          </div>

          {/* Error message (if any) */}
          {error && (
            <div className="mb-4 text-red-600 font-medium text-sm">{error}</div>
          )}

          {/* Success message (if any) */}
          {success && (
            <div className="mb-4 text-green-600 font-medium text-sm">{success}</div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            className="w-full bg-yellow-400 hover:bg-yellow-500 text-white font-semibold py-2 px-4 rounded-lg transition"
          >
            Sign Up
          </button>
        </form>
      </section>
    </main>
  );
}
