'use client';

import React, { useEffect, useState } from 'react';
import Image from 'next/image';
import Navbar from '@/components/Navbar';
import NavbarSignedIn from '@/components/NavbarSignedIn';

export default function Home() {
  const [isSignedIn, setIsSignedIn] = useState(false);
  useEffect(() => {
    const token = localStorage.getItem('token');
    setIsSignedIn(!!token);
  }, []);
  return (
    <main className="min-h-screen bg-gray-50 flex flex-col">
      {isSignedIn ? <NavbarSignedIn /> : <Navbar />}

      {/* Hero Section */}
      <section className="flex-1 flex flex-col justify-center items-center text-center px-6">
        <Image
          src="/logo.png"
          alt="Budget Finder Logo"
          width={200}
          height={200}
          className="mb-6"
        />

        <h2 className="text-4xl sm:text-5xl font-extrabold text-gray-900 mb-4">
          Discover the Best Budgets That Fit Your Lifestyle
        </h2>
        <p className="text-lg sm:text-xl text-gray-600 mb-6 max-w-2xl">
          Budget Finder helps you find and compare budgets to help you find one that works for your lifestyle. 
          You can also create an account to create and save your own budgets, or to review budgets you find.
        </p>

        {/* Search Bar */}
        <div className="w-full max-w-md mb-4">
          <form className="flex">
            <input
              type="text"
              placeholder="Enter keywords to find a budget"
              className="w-full px-4 py-3 rounded-l-full border border-gray-300 text-gray-700 focus:outline-none focus:ring-2 focus:ring-yellow-400"
            />
            <button
              type="submit"
              className="bg-yellow-400 hover:bg-yellow-400 text-white px-6 py-3 rounded-r-full font-semibold transition"
            >
              Search
            </button>
          </form>
        </div>
      </section>
    </main>
  );
}
