'use client';

import React, { useRef, useEffect, useState } from 'react';
import { useParams, useSearchParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import Navbar from '@/components/Navbar';
import BudgetHeader from '@/components/budget/BudgetHeader';
import AmountSection from '@/components/budget/AmountSection';
import IncomeSection from '@/components/budget/IncomeSection';
import ExpenditureSection from '@/components/budget/ExpenditureSection';
import KeywordsSection from '@/components/budget/KeywordsSection';
import ReviewSection from '@/components/budget/ReviewSection';
import {
  getUserData,
  getPublicBudgetOwner,
  getPublicBudgetOwnerUsername,
  getBudgetElementAmount,
  getKeywords,
  getBudgetElementsByParent,
  getIncomeSources,
  getLastUpdated,
  getReviews,
  addReview,
  getMyReview,
  deleteReview,
  savePublicBudget,
} from '@/utils/api';
import { socket } from '@/utils/socket'; 

/**s
 * PublicBudgetDisplay component displays a public budget's details.
 * It fetches budget data based on the URL slug and owner email,
 * allowing users to view expenditures, income sources, and reviews.
 */
export default function PublicBudgetDisplay() {
  const searchParams = useSearchParams(); // Get the search parameters from the URL
  const query = searchParams.get('q'); // Get the search query from the URL
  const textareaRef = useRef<HTMLTextAreaElement>(null); // Reference for the review textarea
  const router = useRouter(); // Router for client-side navigation

  const slug = useParams().slug as string[]; // Get the slug from the URL parameters
  const path = `${slug.join('/')}`; // Join the slug parts to form the full path
  const currentName = slug[slug.length - 1]; // Get the current budget element name
  const budgetName = slug[0]; // Get the budget name

  const [isSignedIn, setIsSignedIn] = useState(false); // User sign-in state
  const [userEmail, setUserEmail] = useState<string | null>(null); // State for user's email

  const ownerEmail = searchParams.get('owner_email'); // Get the owner email from the search parameters
  const [creatorUsername, setCreatorUsername] = useState<string | null>(null); // Username of the budget creator
  const [keywords, setKeywords] = useState<string[]>([]); // Keywords for the budget
  const [elements, setElements] = useState<any[]>([]); // Budget elements (expenditures)
  const [incomeSources, setIncomeSources] = useState<any[]>([]); // Income sources in the budget
  const [amount, setAmount] = useState<number>(0); // Budget amount (money from previously or budgeted)
  const [lastUpdated, setLastUpdated] = useState<string | null>(null); // Last updated timestamp of the budget

  const [error, setError] = useState<string | null>(null); // Error message
  const [loading, setLoading] = useState(true); // Loading state

  const [reviews, setReviews] = useState<any[]>([]); // Reviews for the budget
  const [newRating, setNewRating] = useState<number>(5); // New rating for the review
  const [newText, setNewText] = useState<string>(''); // New text for the review
  const [averageRating, setAverageRating] = useState<number>(0); // Average rating of the budget based on reviews
  // State for managing the user's review
  const [myReview, setMyReview] = useState<{ 
    timestamp: string;
    rating: number;
    text: string;
  } | null>(null);
  const [deletingReview, setDeletingReview] = useState(false); // State to track if the review is being deleted
  const isOwner = userEmail === ownerEmail; // Check if the current user is the owner of the budget
  const [saving, setSaving] = useState(false); // State to track if the budget is being saved
  const [saveSuccess, setSaveSuccess] = useState(false); // State to track if the budget was saved successfully
  const [saveFailed, setSaveFailed] = useState(false); // State to track if saving the budget failed

  // Effect hook to load budget data on mount and when slug or ownerEmail changes
  useEffect(() => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    setIsSignedIn(!!token);

    if (token) {
      // If user is signed in, fetch their email
      getUserData(token)
        .then((res) => setUserEmail(res.email))
        .catch(() => setUserEmail(null));
    }

    if (!budgetName || !ownerEmail) return;

    // Fetch data for the public budget
    Promise.all([
      getLastUpdated(token, budgetName, ownerEmail),
      getBudgetElementAmount(token, budgetName, path, ownerEmail),
      getKeywords(token, budgetName, ownerEmail),
      getBudgetElementsByParent(token, budgetName, path, ownerEmail),
      getIncomeSources(token, budgetName, path, ownerEmail),
      getPublicBudgetOwnerUsername(budgetName, ownerEmail),
      getReviews(budgetName, ownerEmail),
    ])
      .then(([{ last_updated }, { amount }, { keywords }, { elements }, { income_sources }, { username }, { reviews }]) => {
        setLastUpdated(last_updated);
        setAmount(amount);
        setKeywords(keywords);
        setElements(elements);
        setIncomeSources(income_sources);
        setCreatorUsername(username);
        setReviews(reviews);
        if (reviews.length > 0) {
          const avg = reviews.reduce((sum, r) => sum + r.rating, 0) / reviews.length; // Calculate average rating
          setAverageRating(avg);
        } else {
          setAverageRating(0);
        }
      })
      .catch((err) => {
        console.error(err);
        setError('Failed to load public budget.');
      })
      .finally(() => setLoading(false));

    if (token) {
      // If user is signed in, fetch their review for this budget
      getMyReview(token, budgetName, ownerEmail)
        .then((res) => setMyReview(res.review))
        .catch(() => setMyReview(null));
    }

    // Set up socket connection to listen for budget updates
    const roomId = `${ownerEmail}:${budgetName}`; // The room Id for the socket connection
    socket.connect(); // Connect the socket

    // Join the room for budget updates
    socket.emit('join_budget', {
      budget_name: budgetName,
      owner_email: ownerEmail,
    });

    // Listen for review updates and budget updates via socket
    socket.on('review_updated', async () => {
      try {
        const updated = await getReviews(budgetName, ownerEmail); // Fetch updated reviews
        setReviews(updated.reviews);
        const avg = updated.reviews.reduce((sum, r) => sum + r.rating, 0) / updated.reviews.length; // Calculate new average rating
        setAverageRating(avg);
      } catch (err) {
        console.error("Failed to refresh reviews after update");
      }
    });

    // Listen for budget updates via socket
    socket.on('budget_updated', async () => {
      try {
        // Fetch updated budget data
        const [amountData, keywordsData, elementsData, incomeData, timestampData] = await Promise.all([
          getBudgetElementAmount(null, budgetName, path, ownerEmail), 
          getKeywords(null, budgetName, ownerEmail),
          getBudgetElementsByParent(null, budgetName, path, ownerEmail),
          getIncomeSources(null, budgetName, path, ownerEmail),
          getLastUpdated(null, budgetName, ownerEmail),
        ]);
        setAmount(amountData.amount);
        setKeywords(keywordsData.keywords);
        setElements(elementsData.elements);
        setIncomeSources(incomeData.income_sources);
        setLastUpdated(timestampData.last_updated);
      } catch (err) {
        console.error("Failed to update budget data via socket");
      }
    });

    return () => {
      socket.emit('leave_room', roomId); // Leave the room when component unmounts
      socket.off('review_updated'); // Remove review update listener
      socket.off('budget_updated'); // Remove budget update listener
      socket.disconnect(); // Disconnect the socket
    };
  }, [slug, ownerEmail]); // Fetch budget data when slug or ownerEmail changes

  // Effect to adjust textarea height based on content
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'; // Reset height
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`; // Set to scroll height
    }
  }, [newText]);

  // Function to handle review submission
  const handleReviewSubmit = async () => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token || !budgetName || !ownerEmail || !newText.trim()) return;
    try {
      await addReview(token, budgetName, ownerEmail, newRating, newText); // Post the new review
      setNewText('');
      const updated = await getReviews(budgetName, ownerEmail); // Fetch updated reviews
      setReviews(updated.reviews);
      const avg = updated.reviews.reduce((sum, r) => sum + r.rating, 0) / updated.reviews.length; // Calculate new average rating
      setAverageRating(avg);
      const myReview = await getMyReview(token, budgetName, ownerEmail); // Fetch the user's review
      setMyReview(myReview.review);
    } catch (e) {
      console.error('Failed to post review', e);
    }
  };

  // Function to handle saving the budget
  const handleSaveBudget = async () => {
    setSaveFailed(false); // Reset save failed state
    setSaveSuccess(false); // Reset save success state
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token || !budgetName || !ownerEmail) return;
    setSaving(true); // Set saving state to true
    try {
      await savePublicBudget(token, budgetName, ownerEmail); // Save the budget to the user's account
      setSaveSuccess(true); // Set success state to true
      setTimeout(() => setSaveSuccess(false), 3000); // Temporary success message
    } catch (e) {
      console.error("Failed to save budget", e);
      setSaveFailed(true);
      setTimeout(() => setSaveFailed(false), 3000); // Temporary failure message
    } finally {
      setSaving(false); // Reset saving state
    }
  };

  // Function to handle deleting the user's review
  const handleDeleteReview = async () => {
    if (!confirm("Are you sure you want to delete your review?")) return;
    setDeletingReview(true); // Set deleting state to true
    try {
      const token = sessionStorage.getItem('token'); // Get the token from session storage
      await deleteReview(token!, budgetName, ownerEmail!); // Delete the user's review
      setMyReview(null);
      setNewRating(1);
      setNewText('');
      const updated = await getReviews(budgetName, ownerEmail!); // Fetch updated reviews
      setReviews(updated.reviews);
      const avg = updated.reviews.reduce((sum, r) => sum + r.rating, 0) / updated.reviews.length; // Calculate new average rating
      setAverageRating(avg);
    } catch (err) {
      console.error(err);
      alert("Failed to delete your review."); // Should never happen
    } finally {
      setDeletingReview(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      {/* Navigation bar */}
      <Navbar />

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
              {/* Budget header with name, last updated timestamp, and status */}
              <BudgetHeader
                currentName={currentName}
                lastUpdated={lastUpdated}
                elementStatus="public" // Public budgets only
                handleToggleStatus={() => {}}
                readonly={true}
              />

              {/* Show creator username if available */}
              {creatorUsername && (
                <p className="text-left text-sm text-gray-500 mb-4">
                  by {creatorUsername}
                </p>
              )}

              {/* Navigation links for back navigation */}
              {slug.length > 1 ? (
                <div className="flex justify-start gap-4 mb-4">
                  {/* Back button to navigate to the previous page */}
                  <button
                    onClick={() => router.push(`/budget-display/${slug.slice(0, -1).join('/')}${query
                          ? `?q=${encodeURIComponent(query)}&owner_email=${encodeURIComponent(ownerEmail || '')}`
                          : `?owner_email=${encodeURIComponent(ownerEmail || '')}`}`)}
                    className="text-blue-600 hover:underline"
                  >
                    ← Back
                  </button>

                  {/* Back to top button to navigate to the top page */}
                  <button
                    onClick={() => router.push(`/budget-display/${budgetName}${query
                          ? `?q=${encodeURIComponent(query)}&owner_email=${encodeURIComponent(ownerEmail || '')}`
                          : `?owner_email=${encodeURIComponent(ownerEmail || '')}`}`)}
                    className="text-blue-600 hover:underline"
                  >
                    ⬆ Back to top
                  </button>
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
              
              {/* Keywords section to display the keywords */}
              <KeywordsSection
                keywords={keywords}
                newKeywordsInput=""
                setNewKeywordsInput={() => {}}
                keywordError=""
                handleReplaceKeywords={() => {}}
                readonly={true}
              />

              {/* Amount section to display budgeted amount */}
              <AmountSection
                Other={amount}
                incomeSources={incomeSources}
                elements={elements}
                newTotal=""
                setNewTotal={() => {}}
                handleTotalSubmit={() => {}}
                readonly={true}
                isRoot={path === budgetName}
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
                elements={elements}
                expenditure=""
                setExpenditure={() => {}}
                amount=""
                setAmount={() => {}}
                handleAddElement={() => {}}
                elementError=""
                handleDeleteElement={() => {}}
                query={query}
                ownerEmail={ownerEmail}
                readonly={true}
                basePath="budget-display"
              />

              {/* Save budget button */}
              {isSignedIn && !isOwner && (
                <div className="mb-6">
                  <p className="text-xs text-gray-600 mb-2">
                    Attention! Only public parts of the budget will be saved. 
                  </p>
                  <button
                    onClick={handleSaveBudget} // Handle saving the budget
                    disabled={saving}
                    className="px-4 py-2 bg-yellow-500 text-white rounded hover:bg-yellow-600 disabled:opacity-50"
                  >
                    {saving ? 'Saving...' : 'Save Budget'}
                  </button>
                  {saveSuccess && (
                    <p className="text-green-600 text-sm mt-1">Budget saved to your account!</p>
                  )}
                  {saveFailed && (
                    <p className="text-red-600 text-sm mt-1">Failed to save budget. Try again!</p>
                  )}
                </div>
              )}

              {/* Reviews section */}
              <ReviewSection
                isSignedIn={isSignedIn}
                isOwner={isOwner}
                reviews={reviews}
                myReview={myReview}
                newRating={newRating}
                setNewRating={setNewRating}
                newText={newText}
                setNewText={setNewText}
                textareaRef={textareaRef}
                handleReviewSubmit={handleReviewSubmit}
                handleDeleteReview={handleDeleteReview}
                deletingReview={deletingReview}
                averageRating={averageRating}
              />
            </>
          )}
        </div>
      )}
    </div>
  );
}
