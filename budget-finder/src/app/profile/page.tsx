"use client";

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { deleteUser } from '@/utils/api'; // Import your helper function

export default function ProfilePage() {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Get the email from localStorage (or sessionStorage)
  const email = typeof window !== 'undefined' ? localStorage.getItem('userEmail') : null;

  const handleSignOut = async () => {
    if (!email) {
      setError('No user is logged in');
      return;
    }

    try {
      // Call the deleteUser API to remove the user from the database
      const result = await deleteUser(email);
      setSuccess(result.message);

      // Clear the email and any other session data
      localStorage.removeItem('userEmail');

      // Redirect to the sign-in page after successful sign-out
      router.push('/signin');
    } catch (err: any) {
      console.error('Sign out failed:', err);
      setError(err.message);
      setSuccess(null);
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center">
      {/* Display success or error message */}
      {success && <div className="text-green-600 font-medium">{success}</div>}
      {error && <div className="text-red-600 font-medium">{error}</div>}

      <button
        onClick={handleSignOut}
        className="bg-red-600 text-white font-semibold py-2 px-6 rounded-lg transition hover:bg-red-700"
      >
        Sign Out
      </button>
    </div>
  );
}
