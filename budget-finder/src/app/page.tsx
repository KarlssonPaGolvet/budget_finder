'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Image from 'next/image';
import Navbar from '@/components/Navbar';
import NavbarSignedIn from '@/components/NavbarSignedIn';
import { searchBudgetsByKeywords } from '@/utils/api';

export default function Home() {
  const router = useRouter();

  // State to track if the user is signed in
  const [isSignedIn, setIsSignedIn] = useState(false);
  // State for the search input value
  const [input, setInput] = useState('');
  // State to hold any search results (currently unused, but prepared)
  const [searchResults, setSearchResults] = useState<string[]>([]);
  // State to hold any error messages related to searching
  const [error, setError] = useState<string | null>(null);

  // On component mount, check if token is in sessionStorage to determine sign-in status
  useEffect(() => {
    const token = sessionStorage.getItem('token');
    setIsSignedIn(!!token);
  }, []);

  // Handler for search form submission
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = input.trim(); // Trim whitespace from input
    if (trimmed) {
      // Navigate to the search results page with the query as a URL parameter
      router.push(`/search-results?q=${encodeURIComponent(trimmed)}`);
    }
  }

  return (
    <main className="min-h-screen bg-gray-50 flex flex-col">
      {/* Show different navbars based on sign-in status */}
      {isSignedIn ? <NavbarSignedIn /> : <Navbar />}

      {/* Main hero section */}
      <section className="flex-1 flex flex-col justify-center items-center text-center px-6">
        {/* Logo image */}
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
            {/* Text input for keywords */}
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

        {/* Display error message if any */}
        {error && <p className="text-red-500 mt-2">{error}</p>}

        {/* Display search results if any (currently unused, but ready for future use) */}
        {searchResults.length > 0 && (
          <div className="mt-6 w-full max-w-md text-left">
            <h3 className="text-lg font-semibold text-gray-700 mb-2">Matching Budgets:</h3>
            <ul className="space-y-2">
              {searchResults.map((budget, index) => (
                <li key={index} className="p-3 bg-white shadow rounded">
                  {budget}
                </li>
              ))}
            </ul>
          </div>
        )}
      </section>
    </main>
  );
}
