'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useSearchParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import BudgetHeader from '@/components/budget/BudgetHeader';
import AmountSection from '@/components/budget/AmountSection';
import IncomeSection from '@/components/budget/IncomeSection';
import ExpenditureSection from '@/components/budget/ExpenditureSection';
import KeywordsSection from '@/components/budget/KeywordsSection';
import Navbar from '@/components/Navbar';
import { getSavedBudget } from '@/utils/api';

/**
 * Page to display a saved budget with its details.
 * It fetches the budget data based on the slug and original owner from the URL.
 * The budget can be viewed in a read-only mode.
 */
export default function SavedBudgetPage() {
  const params = useParams(); // Get the URL parameters
  const slug = params.slug; // Get the slug from the URL parameters
  const slugArray = Array.isArray(slug) ? slug : [slug]; // Ensure slug is an array
  const savedName = slugArray[0]; // The first part of the slug is the saved budget name
  const path = slugArray.join('/'); // Join the slug parts to form the full path
  const router = useRouter(); // Router for client-side navigation

  const searchParams = useSearchParams(); // Get the search parameters from the URL
  const originalOwner = searchParams.get("original_owner"); // Get the original owner from the search parameters

  const [snapshot, setSnapshot] = useState<any | null>(null); // State to hold the budget snapshot
  const [error, setError] = useState<string | null>(null); // State to hold any error messages
  const [loading, setLoading] = useState(true); // State to indicate loading status

  // Fetch the saved budget data when the component mounts or when savedName or originalOwner changes
  useEffect(() => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token || !savedName || !originalOwner) return;

    setLoading(true); // Set loading to true before fetching data
    // Fetch the saved budget data using the utility function
    getSavedBudget(token, savedName, originalOwner)
      .then(res => {
        setSnapshot(res.snapshot); // Set the fetched snapshot data
        setError(null); // Clear any previous error
      })
      .catch(err => {
        console.error(err); // Log the error to the console
        setError('Failed to load saved budget.');
      })
      .finally(() => setLoading(false)); // Set loading to false after fetching data
  }, [savedName, originalOwner]);

  // Find the current element 
  const element = snapshot?.elements?.find((el: any) => el.path === path);
  // Find all child elements to a specific parent
  const childElements = snapshot?.elements?.filter((el: any) => el.parent_path === path) || [];
  // Find all income sources in the current element
  const incomeSources = snapshot?.income_sources?.filter((s: any) => s.path === path) || [];
  // Determine if the current element is the top-level element
  const isTopLevel = path === savedName;
  // Gets the name of the current element
  const currentName = slugArray[slugArray.length - 1];
  // Gets the amount of the current element, or if top-level, the amount from the budget
  const amount = isTopLevel ? snapshot?.amount || 0 : element?.amount || 0;

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      {/* Navigation bar */}      
      <Navbar />

      <div className="max-w-xl w-full mt-20 px-4 text-gray-700">
        {loading ? (
          <p className="text-center mt-10">Loading saved budget...</p>
        ) : error ? (
          <p className="text-red-500 text-center mt-10">{error}</p>
        ) : snapshot ? (
          <>
            {/* Budget header with name, last updated timestamp, and status */}
            <BudgetHeader
              currentName={currentName}
              lastUpdated={null} // No timestamp for a saved budget
              elementStatus="public"
              handleToggleStatus={() => {}}
              readonly={true} // Read-only mode for a saved budget
            />

            {slugArray.length > 1 && (
              <div className="flex gap-4 mb-4">
                {/* Back button to navigate to the previous page */}
                <button
                  onClick={() => router.push(`/saved-budgets/${slugArray.slice(0, -1).join('/')}?original_owner=${encodeURIComponent(originalOwner || '')}`)}
                  className="text-blue-600 hover:underline"
                >
                  ← Back
                </button>
                {/* Back to top button to navigate to the top page */}
                <button
                  onClick={() => router.push(`/saved-budgets/${savedName}?original_owner=${encodeURIComponent(originalOwner || '')}`)}
                  className="text-blue-600 hover:underline"
                >
                  ⬆ Back to top
                </button>
              </div>
            )}
            {/* If this is a top-level budget, show the back to budgets link */}
            {slugArray.length === 1 && (
              <div className="mb-4">
                  <Link
                  href="/budgets"
                  className="text-blue-600 hover:underline"
                  >
                  ← Back to My Budgets
                  </Link>
              </div>
            )}

            {/* Keyword section to display the keywords */}
            <KeywordsSection
              keywords={snapshot.keywords}
              newKeywordsInput=""
              setNewKeywordsInput={() => {}}
              keywordError=""
              handleReplaceKeywords={() => {}}
              readonly={true}
            />

            {/* Amount section to display the budgeted amount */}
            <AmountSection
              Other={amount}
              incomeSources={incomeSources}
              elements={childElements}
              newTotal=""
              setNewTotal={() => {}}
              handleTotalSubmit={() => {}}
              readonly={true}
              isRoot={isTopLevel}
            />

            {/* Income section to display income sources */}
            <IncomeSection
              incomeSources={incomeSources}
              incomeName=""
              setIncomeName={() => {}}
              incomeAmount=""
              setIncomeAmount={() => {}}
              handleAddIncomeSource={() => {}}
              handleDeleteIncomeSource={() => {}}
              readonly={true}
            />

            {/* Expenditure section to display budget elements */}
            <ExpenditureSection
              elements={childElements}
              expenditure=""
              setExpenditure={() => {}}
              amount=""
              setAmount={() => {}}
              handleAddElement={() => {}}
              elementError=""
              handleDeleteElement={() => {}}
              query={null}
              ownerEmail={originalOwner}
              readonly={true}
              basePath="saved-budgets"
            />
          </>
        ) : null}
      </div>
    </div>
  );
}
