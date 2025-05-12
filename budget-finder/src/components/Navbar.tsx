// components/Navbar.tsx

import React from 'react';
import Link from 'next/link';

// Navbar component displays a fixed header with a title and navigation links
export default function Navbar() {
  return (
    // Main header container with padding, spacing, white background, and drop shadow
    <header className="w-full px-6 py-4 flex justify-between items-center bg-white shadow-md">
      
      {/* App title styled with yellow text and bold black drop shadow for contrast */}
      <h1
        className="text-2xl font-bold text-yellow-400"
        style={{
          textShadow:
            "1px 1px 0 black, -1px -1px 0 black, 1px -1px 0 black, -1px 1px 0 black, 0px 1px 0 black, 1px 0px 0 black, 0px -1px 0 black, -1px 0px 0 black"
        }}
      >
        Budget Finder
      </h1>

      {/* Navigation menu with spacing between links and hover effect */}
      <nav className="space-x-4">
        <Link href="/" className="text-gray-700 hover:text-yellow-400">Home</Link>
        <Link href="/signin" className="text-gray-700 hover:text-yellow-400">Sign in</Link>
        <Link href="/signup" className="text-gray-700 hover:text-yellow-400">Sign up</Link>
      </nav>
    </header>
  );
}
