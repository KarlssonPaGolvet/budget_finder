'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { signOut } from '@/utils/api';
import { socket } from '@/utils/socket';

/**
 * Navbar component for managing navigation and sign-in state
 * Displays different links based on whether the user is signed in or not
 */
export default function Navbar() {
  // State to manage sign-in status
  const [isSignedIn, setIsSignedIn] = useState<boolean | null>(null);
  // Router for client-side navigation
  const router = useRouter();

  // Effect to check sign-in status on component mount
  useEffect(() => {
    const token = sessionStorage.getItem('token'); // Retrieve token from session storage
    setIsSignedIn(!!token);
  }, []);

  // Handles sign-out logic
  const handleSignOut = async () => {
    const token = sessionStorage.getItem('token'); // Retrieve token from session storage
    if (!token) {
      alert('No user is logged in.'); // Alert if no token is found
      return;
    }

    try {
      // Call backend to sign out the user, then clear sessionStorage and redirect to sign-in page
      await signOut(token);
      sessionStorage.removeItem('token'); // Remove token from session storage
      if (socket?.connected) {
        socket.disconnect(); // Disconnect socket if connected, important for real-time features
      }
      router.push('/signin'); // Redirect to sign-in page
    } catch (err: any) {
      console.error('Sign-out failed:', err);
      alert('Sign-out failed: ' + err.message);
    }
  };

  return (
    // Header container with padding, layout, background, and shadow styling
    <header className="w-full px-6 py-4 flex justify-between items-center bg-white shadow-md">
      {/* Website title styled with yellow text and bold black drop shadow for contrast */}
      <h1
        className="text-2xl font-bold text-yellow-400"
        style={{
          textShadow:
            "1px 1px 0 black, -1px -1px 0 black, 1px -1px 0 black, -1px 1px 0 black, 0px 1px 0 black, 1px 0px 0 black, 0px -1px 0 black, -1px 0px 0 black"
        }}
      >
        Budget Finder
      </h1>

      <nav className="space-x-4">
        <Link href="/" className="text-gray-700 hover:text-yellow-400">Home</Link>

        {/* Conditional rendering of navigation links based on sign-in status */}
        {isSignedIn ? (
          <>
            <Link href="/profile" className="text-gray-700 hover:text-yellow-400">Profile</Link>
            {/* Sign out button triggers signOut handler */}
            <button
              onClick={handleSignOut} 
              className="text-gray-700 hover:text-yellow-400"
            >
              Sign out
            </button>
          </>
        ) : (
          <>
            <Link href="/signin" className="text-gray-700 hover:text-yellow-400">Sign in</Link>
            <Link href="/signup" className="text-gray-700 hover:text-yellow-400">Sign up</Link>
          </>
        )}
      </nav>
    </header>
  );
}
