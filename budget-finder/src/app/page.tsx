import React from 'react';
import { Metadata } from 'next';
import Image from 'next/image';

export const metadata: Metadata = {
  title: 'Budget Finder',
  description: 'Find the best budgets that fit your lifestyle',
};

export default function Home() {
  return (
    <main className="min-h-screen bg-gray-50 flex flex-col">
      {/* Navbar */}
      <header className="w-full px-6 py-4 flex justify-between items-center bg-white shadow-md">
        <h1 className="text-2xl font-bold text-yellow-600">Budget Finder</h1>
        <nav className="space-x-4">
          <a href="#" className="text-gray-700 hover:text-yellow-600">Home</a>
          <a href="#" className="text-gray-700 hover:text-yellow-600">Sign in</a>
          <a href="#" className="text-gray-700 hover:text-yellow-600">Sign up</a>
        </nav>
      </header>

      {/* Hero Section */}
      <section className="flex-1 flex flex-col justify-center items-center text-center px-6">
        {/* Logo Image */}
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
              className="bg-yellow-500 hover:bg-yellow-600 text-white px-6 py-3 rounded-r-full font-semibold transition"
            >
              Search
            </button>
          </form>
        </div>
      </section>
    </main>
  );
}
