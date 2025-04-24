"use client";

import React, { useState } from 'react';
import dynamic from 'next/dynamic'; // Import dynamic from next
import { signInIfUserExist } from '@/utils/api';
import { useRouter } from 'next/navigation';

const Navbar = dynamic(() => import('@/components/Navbar'), { ssr: false }); // Disable SSR for Navbar

export default function SignInPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const router = useRouter();
  
  const [isClient, setIsClient] = useState(false); // state to check if it's client-side

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    setError('');
    setSuccess('');

    try {
      const result = await signInIfUserExist({ email, password });
      console.log(result.message);

      // If sign-in is successful, display success message and redirect
      setSuccess(result.message);
      setError('');
      
      // Save the email to local storage for later use
      localStorage.setItem('userEmail', email);

      // Redirect to the profile page after successful sign-in
      router.push('/profile');
    } catch (err: any) {
      console.error('Sign-in failed:', err);
      setError(err.message);
      setSuccess('');
    }
  };

  // Set isClient to true after the component mounts on the client
  React.useEffect(() => {
    setIsClient(true);
  }, []);

  if (!isClient) {
    return null; // Return null while waiting for client-side rendering
  }

  return (
    <main className="min-h-screen flex flex-col bg-gray-50">
      <Navbar /> {/* Navbar will now only load on the client */}

      <section className="flex-1 flex flex-col items-center justify-center px-4">
        <h1
          className="text-4xl font-bold text-yellow-400 mb-6"
          style={{
            textShadow:
              '1px 1px 0 black, -1px -1px 0 black, 1px -1px 0 black, -1px 1px 0 black, 0px 1px 0 black, 1px 0px 0 black, 0px -1px 0 black, -1px 0px 0 black',
          }}
        >
          Sign in to Your Account
        </h1>
        <form
          className="w-full max-w-sm bg-white p-8 rounded-lg shadow-md"
          onSubmit={handleSubmit}
        >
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
          {error && (
            <div className="mb-4 text-red-600 font-medium text-sm">{error}</div>
          )}
          {success && (
            <div className="mb-4 text-green-600 font-medium text-sm">{success}</div>
          )}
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
