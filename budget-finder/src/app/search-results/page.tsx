'use client';

import { useSearchParams, useRouter } from 'next/navigation';
import React, { useEffect, useState } from 'react';
import {
  searchBudgetsByKeywords,
  getPublicBudgetOwnerUsername
} from '@/utils/api';
import type { SearchBudgetResult } from '@/utils/api';
import Navbar from '@/components/Navbar';
import NavbarSignedIn from '@/components/NavbarSignedIn';

// Extend SearchBudgetResult to include owner's username and email for enriched display
interface EnrichedResult extends SearchBudgetResult {
  ownerUsername?: string;  // Username of budget owner, optional
  owner_email: string;     // Owner's email, required for navigation
}

export default function SearchResultsPage() {
  // Hook to get query parameters from URL (e.g. ?q=keyword)
  const searchParams = useSearchParams();
  // Router hook for programmatic navigation
  const router = useRouter();
  // Extract search query from URL
  const query = searchParams.get('q');

  // Local state to track sign-in status, search results, errors, and loading state
  const [isSignedIn, setIsSignedIn] = useState(false);
  const [results, setResults] = useState<EnrichedResult[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true); // Loading flag to show searching message

  // Effect triggered when search query changes
  useEffect(() => {
    const token = sessionStorage.getItem('token');
    setIsSignedIn(!!token);  // Update sign-in state

    if (!query) {
      // If no query present, stop loading and return early
      setLoading(false);
      return;
    }

    // Split query by whitespace to get individual keywords
    const keywords = query.split(/\s+/);

    setLoading(true);  // Start loading indicator

    // Search budgets by keywords
    searchBudgetsByKeywords(keywords)
      .then(async (res) => {
        const enrichedResults: EnrichedResult[] = [];

        // For each budget found, fetch the owner's username to enrich display
        for (const budget of res.budgets) {
          try {
            // Get username of budget owner using budget name and owner email
            const { username } = await getPublicBudgetOwnerUsername(budget.name, budget.owner_email);
            enrichedResults.push({
              ...budget,
              ownerUsername: username, // Add username to the budget object
            });
          } catch {
            // If fetching username fails, skip enriching that budget
          }
        }

        // Update state with enriched search results
        setResults(enrichedResults);
        setLoading(false);  // End loading indicator
      })
      .catch((err) => {
        // Handle errors during search or enrichment
        setError(err.message || 'Search failed.');
        setLoading(false);  // End loading even on error
      });
  }, [query]);

  // Handler to open a selected budget page with owner email in URL params
  const handleOpenBudget = (budget: EnrichedResult) => {
    router.push(`/budget-display/${budget.name}?q=${encodeURIComponent(query || '')}&owner_email=${encodeURIComponent(budget.owner_email)}`);
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Navbar changes based on whether user is signed in */}
      <div className="w-full shadow bg-white z-10">
        {isSignedIn ? <NavbarSignedIn /> : <Navbar />}
      </div>

      {/* Main content */}
      <main className="flex-1 px-6 py-12 text-center">
        <h1 className="text-3xl text-gray-700 font-bold mb-6">Search Results</h1>

        {/* Display search query if present */}
        {query && (
          <p className="mb-4 text-gray-600">
            Results for: <strong>{query}</strong>
          </p>
        )}

        {/* Show loading message while searching */}
        {loading ? (
          <p className="text-gray-600">Searching...</p>
        ) : 
        /* Show error message if any */
        error ? (
          <p className="text-red-500">{error}</p>
        ) : 
        /* Show list of results if found */
        results.length > 0 ? (
          <ul className="max-w-xl text-gray-700 mx-auto space-y-3">
            {results.map((budget, index) => (
              <li
                key={`${budget.name}-${budget.owner_email}-${index}`} // Unique key combining name and owner email
                className="p-4 bg-white shadow rounded text-left hover:bg-gray-50 cursor-pointer"
                onClick={() => handleOpenBudget(budget)} // Navigate on click
              >
                <div className="font-semibold">{budget.name}</div>
                {/* Show owner username if available */}
                {budget.ownerUsername && (
                  <div className="text-sm text-gray-500">by {budget.ownerUsername}</div>
                )}
              </li>
            ))}
          </ul>
        ) : (
          /* Show no results message if no budgets found */
          <p className="text-gray-500">No matching budgets found.</p>
        )}
      </main>
    </div>
  );
}
