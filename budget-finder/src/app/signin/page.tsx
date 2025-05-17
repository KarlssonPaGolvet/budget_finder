"use client"; // Enables usage of client-side features like useState, useRouter, and sessionStorage

import React, { useState } from 'react';
import { signIn } from '@/utils/api';
import { useRouter } from 'next/navigation';
import Navbar from '@/components/Navbar';

// SignInPage handles user authentication and redirects to the profile page on success
export default function SignInPage() {
  // Form input states
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  // Feedback message states
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const router = useRouter();

  // State to ensure the component only renders on the client
  const [isClient, setIsClient] = useState(false);

  // Submit handler for the login form
  const submit = async (e: React.FormEvent) => {
    e.preventDefault();

    setError('');
    setSuccess('');

    try {
      // Attempt login via API utility
      const result = await signIn({ email, password });
      console.log(result.message);

      // Show success message and store token in sessionStorage
      setSuccess(result.message);
      setError('');
      sessionStorage.setItem('token', result.data);

      // Redirect to profile after successful login
      router.push('/profile');
    } catch (err: any) {
      console.error('Sign-in failed:', err);
      setError(err.message);
      setSuccess('');
    }
  };

  // Mark component as client-rendered after mount
  React.useEffect(() => {
    setIsClient(true);
  }, []);

  // Prevent hydration mismatch by rendering nothing until client-side
  if (!isClient) {
    return null;
  }

  return (
    <main className="min-h-screen flex flex-col bg-gray-50">
      {/* Top navigation bar */}
      <Navbar />

      {/* Centered sign-in form section */}
      <section className="flex-1 flex flex-col items-center justify-center px-4">
        {/* Page heading with shadow styling */}
        <h1
          className="text-4xl font-bold text-yellow-400 mb-6"
          style={{
            textShadow:
              '1px 1px 0 black, -1px -1px 0 black, 1px -1px 0 black, -1px 1px 0 black, 0px 1px 0 black, 1px 0px 0 black, 0px -1px 0 black, -1px 0px 0 black',
          }}
        >
          Sign in to Your Account
        </h1>

        {/* Login form */}
        <form
          className="w-full max-w-sm bg-white p-8 rounded-lg shadow-md"
          onSubmit={submit}
        >
          {/* Email Field */}
          <div className="mb-2">
            <label className="block text-gray-700 font-medium mb-2" htmlFor="email">
              Email
            </label>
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

          {/* Password Field */}
          <div className="mb-2">
            <label className="block text-gray-700 font-medium mb-2" htmlFor="password">
              Password
            </label>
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

          {/* Error Message */}
          {error && (
            <div className="mb-4 text-red-600 font-medium text-sm">{error}</div>
          )}

          {/* Success Message */}
          {success && (
            <div className="mb-4 text-green-600 font-medium text-sm">{success}</div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            className="w-full bg-yellow-400 hover:bg-yellow-500 text-white font-semibold py-2 px-4 rounded-lg transition"
          >
            Sign In
          </button>
        </form>
      </section>
    </main>
  );
}
