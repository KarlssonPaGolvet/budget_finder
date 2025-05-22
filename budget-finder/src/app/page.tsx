'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Image from 'next/image';
import Navbar from '@/components/Navbar';
import NavbarSignedIn from '@/components/NavbarSignedIn';

// Home component serves as the main page for the website
// It displays a logo, a search bar, and a description of the website
// On the home page, it is possible to search for budgets by keywords
// and navigate to the search results page
export default function Home() {
  const router = useRouter();

  // State to track if the user is signed in
  const [isSignedIn, setIsSignedIn] = useState(false);
  // State for the search input value
  const [input, setInput] = useState('');

  // When page is opened, check if a user is signed in or not
  useEffect(() => {
    const token = sessionStorage.getItem('token');
    setIsSignedIn(!!token);
  }, []);

  // Handler for searching budgets
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault(); // Prevent reloading of the page
    const trimmed = input.trim(); // Trim whitespace from input
    if (trimmed) {
      // Navigate to the search results page with the query as a URL parameter
      router.push(`/search-results?q=${encodeURIComponent(trimmed)}`);
    }
  }

  return (
    <main className="min-h-screen bg-gray-50 flex flex-col">
      {/* Show different navigation bars based on whether user is signed in or not */}
      {isSignedIn ? <NavbarSignedIn /> : <Navbar />}

      {/* Main section */}
      <section className="flex-1 flex flex-col justify-center items-center text-center px-6">
        {/* Logo image (AI generated logo) */}
        <Image
          src="/logo.png"
          alt="Budget Finder Logo"
          width={200}
          height={200}
          className="mb-6"
        />

        {/* Main heading */}
        <h2 className="text-4xl sm:text-5xl font-extrabold text-gray-900 mb-4">
          Discover the Best Budgets That Fit Your Lifestyle
        </h2>

        {/* Description paragraph */}
        <p className="text-lg sm:text-xl text-gray-600 mb-6 max-w-2xl">
          Budget Finder helps you find and compare budgets to help you find one that works for your lifestyle. 
          You can also create an account to create and save your own budgets, or to review budgets you find.
        </p>

        {/* Search bar */}
        <div className="w-full max-w-md mb-4">
          <form className="flex" onSubmit={handleSearch}> 
            {/* Text input for keywords for use in search */}
            <input
              type="text"
              placeholder="Enter keywords to find a budget"
              value={input}
              onChange={(e) => setInput(e.target.value)} // Update input state on change
              className="w-full px-4 py-3 rounded-l-full border border-gray-300 text-gray-700 focus:outline-none focus:ring-2 focus:ring-yellow-400"
            />
            {/* Submit button */}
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
