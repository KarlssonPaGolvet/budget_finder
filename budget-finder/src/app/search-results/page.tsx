'use client';

import { useSearchParams, useRouter } from 'next/navigation';
import React, { useEffect, useState } from 'react';
import {
  searchBudgetsByKeywords,
  getPublicBudgetOwnerUsername, 
  getAverageRating,
} from '@/utils/api';
import type { SearchBudgetResult } from '@/utils/api';
import Navbar from '@/components/Navbar';

/** 
 * Extend SearchBudgetResult to include owner's username and email for enriched display
 */ 
interface EnrichedResult extends SearchBudgetResult {
  ownerUsername?: string;  // Username of budget owner, optional
  owner_email: string;     // Owner's email, required for navigation
  averageRating?: number;  // Average rating of the budget, optional
  last_updated: string;    // Last updated date
}

export default function SearchResultsPage() {
  // Hook to get query parameters from URL (e.g. ?q=keyword)
  const searchParams = useSearchParams();
  // Router hook for programmatic navigation
  const router = useRouter();
  // Extract search query from URL
  const query = searchParams.get('q');

  // Local state to track search results, errors, and loading state
  const [results, setResults] = useState<EnrichedResult[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true); // Loading flag to show searching message
  const [sortMode, setSortMode] = useState<'last_updated' | 'rating_low' | 'rating_high'>('last_updated'); // Sorting modes


  // Effect triggered when search query changes or sort mode is changed
  useEffect(() => {
    if (!query) {
      // If no query present, stop loading and return early
      setLoading(false);
      return;
    }

    // Split query by whitespace to get individual keywords
    const keywords = query.split(/\s+/);

    setLoading(true); // Start loading indicator

    // Search budgets by keywords
    searchBudgetsByKeywords(keywords)
      .then(async (res) => {
        const enrichedResults: EnrichedResult[] = [];

        // For each budget found, fetch the owner's username to enrich display
        for (const budget of res.budgets) {
          try {
            const [{ username }, { average_rating }] = await Promise.all([
              getPublicBudgetOwnerUsername(budget.name, budget.owner_email),
              getAverageRating(budget.name, budget.owner_email)
            ]);
            enrichedResults.push({
              ...budget,
              ownerUsername: username, // Add username to the budget object
              averageRating: average_rating,  // Add average rating to the budget object
              last_updated: budget.last_updated // Add last updated date
            });
          } catch {
            // If fetching data fails, skip enriching that budget
          }
        }

        // Sort results according to selected sort mode
        const sortedResults = [...enrichedResults].sort((a, b) => {
          if (sortMode === 'last_updated') {
            return new Date(b.last_updated!).getTime() - new Date(a.last_updated!).getTime();
          }
          if (sortMode === 'rating_high') {
            return (b.averageRating || 0) - (a.averageRating || 0);
          }
          if (sortMode === 'rating_low') {
            return (a.averageRating || 0) - (b.averageRating || 0);
          }
          return 0;
        });

        // Update state with enriched search results
        setResults(sortedResults);
        setLoading(false);  // End loading indicator
      })
      .catch((err) => {
        // Handle errors during search or enrichment
        setError(err.message || 'Search failed.');
        setLoading(false);  // End loading indicator
      });
  }, [query, sortMode]); // Update if query or sort mode changes

  // Handler to open a selected budget page with owner email in URL params
  const handleOpenBudget = (budget: EnrichedResult) => {
    router.push(`/budget-display/${budget.name}?q=${encodeURIComponent(query || '')}&owner_email=${encodeURIComponent(budget.owner_email)}`);
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Navigation bar */}
      <Navbar />

      {/* Main content */}
      <main className="flex-1 px-6 py-12 text-center">
        <h1 className="text-3xl text-gray-700 font-bold mb-6">Search Results</h1>

        {/* Display search query if present */}
        {query && (
          <p className="mb-4 text-gray-600">
            Results for: <strong>{query}</strong>
          </p>
        )}

        {/* Sort options */}
        <div className="mb-6 text-sm text-gray-600">
          Sort by:{' '}
          <select
            value={sortMode}
            onChange={(e) => setSortMode(e.target.value as typeof sortMode)}
            className="border rounded px-2 py-1 ml-2"
          >
            <option value="last_updated">Last Updated</option>
            <option value="rating_high">Rating: High to Low</option>
            <option value="rating_low">Rating: Low to High</option>
          </select>
        </div>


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
                key={`${budget.name}-${budget.owner_email}-${index}`} // Unique key for React to identify items
                className="relative p-4 bg-white shadow rounded text-left hover:bg-gray-50 cursor-pointer"
                onClick={() => handleOpenBudget(budget)} // Navigate on click
              >
                {/* Show when the budget was last updated */}
                <div className="absolute top-2 right-4 text-xs text-gray-400">
                  Last updated: {new Date(budget.last_updated).toLocaleDateString()}
                </div>

                {/* Budget name */}
                <div className="font-semibold">{budget.name}</div>

                {/* Show owner username if available */}
                {budget.ownerUsername && (
                  <div className="text-sm text-gray-500">by {budget.ownerUsername}</div>
                )}

                {/* Show the average rating of the budget */}
                {typeof budget.averageRating === 'number' && (
                  <div className="text-sm text-yellow-600">
                    {budget.averageRating > 0
                      ? `⭐ ${budget.averageRating.toFixed(1)}`
                      : 'No reviews yet'}
                  </div>
                )}
              </li>

            ))}
          </ul>
        ) : (
          /* Show no results message if no budgets found */
          <p className="text-gray-500">No matching budgets found</p>
        )}
      </main>
    </div>
  );
}
