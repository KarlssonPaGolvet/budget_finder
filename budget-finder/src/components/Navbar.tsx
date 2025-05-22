// components/Navbar.tsx

import React from 'react';
import Link from 'next/link';

// Navbar component displays a header with navigation links for unauthenticated users
// It includes a title and links to Home, Sign in, and Sign up pages
export default function Navbar() {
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

      {/* Navigation menu */}
      <nav className="space-x-4">
        <Link href="/" className="text-gray-700 hover:text-yellow-400">Home</Link> {/* Link to the home page */}
        <Link href="/signin" className="text-gray-700 hover:text-yellow-400">Sign in</Link> {/* Link to the sign-in page */}
        <Link href="/signup" className="text-gray-700 hover:text-yellow-400">Sign up</Link> {/* Link to the sign-up page */}
      </nav>
    </header>
  );
}
