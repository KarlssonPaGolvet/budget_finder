'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useSearchParams } from 'next/navigation';
import Link from 'next/link';
import Navbar from '@/components/Navbar';
import NavbarSignedIn from '@/components/NavbarSignedIn';
import {
  getUserData,
  getPublicBudgetOwner,
  getPublicBudgetOwnerUsername,
  getBudgetElementAmount,
  getKeywords,
  getBudgetElementsByParent,
  getIncomeSources,
  getLastUpdated,
} from '@/utils/api';

export default function PublicBudgetDisplay() {
  // Get URL parameters and search query params
  const params = useParams();
  const searchParams = useSearchParams();
  const query = searchParams.get('q'); // Search query for navigation back

  // Extract slug from params (can be an array or string)
  const slug = params.slug;
  // Ensure slug is an array for consistent processing
  const slugArray = Array.isArray(slug) ? slug : [slug];
  // Create full path string by joining slug parts with '/'
  const path = `${slugArray.join('/')}`;
  // Current budget element name is last in the slug array
  const currentName = slugArray[slugArray.length - 1];
  // Top-level budget name is the first in slug array
  const budgetName = slugArray[0];

  // Local state for user sign-in, data loading and display
  const [isSignedIn, setIsSignedIn] = useState(false);
  const [userEmail, setUserEmail] = useState<string | null>(null);
  // Owner email is retrieved from the query string for public budgets
  const ownerEmail = searchParams.get('owner_email');
  const [creatorUsername, setCreatorUsername] = useState<string | null>(null);
  const [keywords, setKeywords] = useState<string[]>([]);
  const [elements, setElements] = useState<any[]>([]); // Budget expenditures/children
  const [incomeSources, setIncomeSources] = useState<any[]>([]);
  const [amount, setAmount] = useState<number>(0); // Budget amount (money from previously or budgeted)
  const [error, setError] = useState<string | null>(null); // Error message
  const [loading, setLoading] = useState(true); // Loading state
  const [lastUpdated, setLastUpdated] = useState<string | null>(null);

  // Effect hook to load budget data on mount and when slug or ownerEmail changes
  useEffect(() => {
    const token = sessionStorage.getItem('token');
    setIsSignedIn(!!token); // Track if user is signed in

    // If user is signed in, fetch their email for context
    if (token) {
      getUserData(token)
        .then((res) => setUserEmail(res.email))
        .catch(() => setUserEmail(null)); // Clear if error
    }

    // Ensure required parameters exist before proceeding
    if (!budgetName || !ownerEmail) return;

    // Load all required budget data in parallel using Promise.all
    Promise.all([
      getLastUpdated(token, budgetName, ownerEmail),               // Fetch last updated timestamp
      getBudgetElementAmount(token, budgetName, path, ownerEmail), // Fetch budget amount
      getKeywords(token, budgetName, ownerEmail),                  // Fetch keywords
      getBudgetElementsByParent(token, budgetName, path, ownerEmail), // Fetch child elements
      getIncomeSources(token, budgetName, path, ownerEmail),       // Fetch income sources
      getPublicBudgetOwnerUsername(budgetName, ownerEmail),        // Fetch creator's username
    ])
      .then(([{ last_updated }, { amount }, { keywords }, { elements }, { income_sources }, { username }]) => {
        setLastUpdated(last_updated);
        setAmount(amount);
        setKeywords(keywords);
        setElements(elements);
        setIncomeSources(income_sources);
        setCreatorUsername(username);
      })
      .catch((err) => {
        console.error(err);
        setError('Failed to load public budget.');
      })
      .finally(() => setLoading(false)); // Set loading to false after all requests finish
  }, [slug, ownerEmail]);

  // Calculate total income by summing amounts from income sources
  const totalIncome = incomeSources.reduce((acc, src) => acc + src.amount, 0);
  // Calculate total expenditures by summing amounts from child elements
  const totalExpenditures = elements.reduce((acc, el) => acc + el.amount, 0);
  // Calculate remaining amount = budget amount + income - expenditures
  const remainingAmount = amount + totalIncome - totalExpenditures;

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      {/* Show appropriate navbar depending on sign-in status */}
      {isSignedIn ? <NavbarSignedIn /> : <Navbar />}

      {/* Show loading message until data is fetched */}
      {loading ? (
        <p className="text-center text-gray-600 mt-10">Loading budget...</p>
      ) : (
        <div className="max-w-xl text-gray-700 w-full px-4">
          {/* Show error message if any */}
          {error ? (
            <p className="text-red-500 text-center mt-10">{error}</p>
          ) : (
            <>
              {/* Budget title and when it was last updated in local time */}
              <div className="flex justify-between items-end mb-2 mt-10">
                <h1 className="text-3xl font-bold">Budget: {currentName}</h1>
                {lastUpdated && (
                  <span className="text-sm text-gray-500 ml-4 whitespace-nowrap">
                    Last updated: {new Date(lastUpdated).toLocaleString()}
                  </span>
                )}
              </div>

              {/* Show creator username if available */}
              {creatorUsername && (
                <p className="text-left text-sm text-gray-500 mb-4">
                  by {creatorUsername}
                </p>
              )}

              {/* Navigation links for hierarchy navigation */}
              {slugArray.length > 1 ? (
                <div className="flex justify-start gap-4 mb-4">
                  {/* Link to parent budget element */}
                  <Link
                    href={`/budget-display/${slugArray.slice(0, -1).join('/')}${query ? `?q=${encodeURIComponent(query)}&owner_email=${encodeURIComponent(ownerEmail || '')}` : `?owner_email=${encodeURIComponent(ownerEmail || '')}`}`}
                    className="text-blue-600 hover:underline"
                  >
                    ← Back
                  </Link>

                  {/* Link back to top-level budget */}
                  <Link
                    href={`/budget-display/${budgetName}${query ? `?q=${encodeURIComponent(query)}&owner_email=${encodeURIComponent(ownerEmail || '')}` : `?owner_email=${encodeURIComponent(ownerEmail || '')}`}`}
                    className="text-blue-600 hover:underline"
                  >
                    ⬆ Back to top
                  </Link>
                </div>
              ) : (
                <div className="flex justify-start mb-4">
                  {/* Link back to search results */}
                  <Link
                    href={`/search-results${query ? `?q=${encodeURIComponent(query)}` : ''}`}
                    className="text-blue-600 hover:underline"
                  >
                    ← Back to results
                  </Link>
                </div>
              )}

              {/* Keywords section */}
              <div className="mb-6">
                <h2 className="text-xl font-semibold mb-2">Keywords</h2>
                {keywords.length > 0 ? (
                  <div className="flex flex-wrap gap-2">
                    {keywords.map((k, i) => (
                      <span key={i} className="px-3 py-1 bg-yellow-100 rounded-full text-sm">
                        {k}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="text-gray-500">No keywords.</p>
                )}
              </div>

              {/* Budgeted amount or "money from previously" display */}
              <div className="mb-6">
                <h2 className="text-xl font-semibold mb-2">
                  {path === budgetName ? 'Money from Previously' : 'Budgeted Amount'}
                </h2>
                <p>${amount.toFixed(2)}</p>
              </div>

              {/* Income sources section */}
              <div className="mb-6">
                <h2 className="text-xl font-semibold mb-2">Income Sources</h2>
                {incomeSources.length > 0 ? (
                  <ul className="list-disc ml-5">
                    {incomeSources.map((src, i) => (
                      <li key={i}>{src.source_name}: ${src.amount.toFixed(2)}</li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-gray-500">No income sources.</p>
                )}
              </div>

              {/* Expenditures section */}
              <div className="mb-6">
                <h2 className="text-xl font-semibold mb-2">Expenditures</h2>
                {elements.length > 0 ? (
                  <ul className="space-y-2">
                    {elements.map((el, i) => (
                      <li key={i} className="flex justify-between items-center">
                        {/* Link to expenditure if public, otherwise plain text */}
                        {el.status === 'public' ? (
                          <Link
                            href={`/budget-display/${el.path}${query ? `?q=${encodeURIComponent(query)}&owner_email=${encodeURIComponent(ownerEmail || '')}` : `?owner_email=${encodeURIComponent(ownerEmail || '')}`}`}
                            className="text-blue-600 hover:underline"
                          >
                            {el.name} (${el.amount.toFixed(2)})
                          </Link>
                        ) : (
                          <span className="text-gray-600">
                            {el.name} (${el.amount.toFixed(2)})
                          </span>
                        )}
                        {/* Status label */}
                        <span
                          className={`text-sm ${
                            el.status === 'public' ? 'text-green-600' : 'text-red-500'
                          }`}
                        >
                          [{el.status}]
                        </span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-gray-500">No expenditures.</p>
                )}
              </div>

              {/* Remaining amount display with color coding */}
              <div className="mb-6">
                <h2 className="text-xl font-semibold mb-2">Remaining Amount</h2>
                <p className={remainingAmount < 0 ? 'text-red-600 font-bold' : 'text-green-600 font-bold'}>
                  ${remainingAmount.toFixed(2)}
                </p>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
}
