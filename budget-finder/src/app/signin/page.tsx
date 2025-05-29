"use client"; // Enables usage of client-side features

import React, { useState, useEffect } from 'react';
import { signIn } from '@/utils/api';
import { useRouter } from 'next/navigation';
import Navbar from '@/components/Navbar';

/**
 * SignInPage component for user authentication
 * It includes a form for email and password input, error handling, and success messages
 */ 
export default function SignInPage() {
  // State variables for email and password input
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  // State variables for error and success messages
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const [initialCheckDone, setInitialCheckDone] = useState(false);
  
  // Router for client-side navigation
  const router = useRouter();

  // State variable to track if the component is client-rendered
  const [isClient, setIsClient] = useState(false);

  // Effect to set the isClient state to true after the component mounts
  // It also checks if the user is already signed in and redirects accordingly
  useEffect(() => {
    setIsClient(true);

    // Check if the user is already signed in, if so redirect to profile page
    const token = sessionStorage.getItem('token'); 
    if (token) {
      router.push('/profile');
    }
  }, []);

  // Check if the component is client-rendered
  // If not, return null to avoid rendering on the server
  if (!isClient) {
    return null;
  }

  // Handler for sign-in form submission
  const handleSignin = async (e: React.FormEvent) => {
    e.preventDefault(); // Prevent reloading of the page

    setError(''); // Clear previous error message
    setSuccess(''); // Clear previous success message

    try {
      // Call the signIn function from the API utility
      const result = await signIn({ email, password });
      console.log(result.message); // Log the result message

      // Set success message and store token in session storage
      setSuccess(result.message); 
      setError('');
      sessionStorage.setItem('token', result.data);

      // Redirect to the profile page after successful sign-in
      router.push('/profile');
    } catch (err: any) {
      // Handle error during sign-in
      // Log the error message and set error state
      console.error('Sign-in failed:', err);
      setError(err.message);
      setSuccess('');
    }
  };

  return (
    // Main container for the sign-in page
    // It includes a navigation bar and a centered sign-in form
    <main className="min-h-screen flex flex-col bg-gray-50">
      {/* Navigation bar */}
      <Navbar />

      {/* Centered sign-in form */}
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

        {/* Sign-in form */}
        <form
          className="w-full max-w-sm bg-white p-8 rounded-lg shadow-md"
          onSubmit={handleSignin} // Handle form submission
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
              onChange={(e) => setEmail(e.target.value)} // Update email state on change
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
              onChange={(e) => setPassword(e.target.value)} // Update password state on change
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
