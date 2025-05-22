'use client';

import React, { useRef, useEffect, useState } from 'react';
import { useParams, useSearchParams } from 'next/navigation';
import Link from 'next/link';
import Navbar from '@/components/Navbar';
import BudgetHeader from '@/components/budget/BudgetHeader';
import AmountSection from '@/components/budget/AmountSection';
import IncomeSection from '@/components/budget/IncomeSection';
import ExpenditureSection from '@/components/budget/ExpenditureSection';
import KeywordsSection from '@/components/budget/KeywordsSection';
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
  getReviews,
  addReview,
  getMyReview,
  deleteReview,
  savePublicBudget,
} from '@/utils/api';
import { socket } from '@/utils/socket'; 


export default function PublicBudgetDisplay() {
  // Get URL parameters and search query params
  const params = useParams();
  const searchParams = useSearchParams();
  const query = searchParams.get('q'); // Search query for navigation back
  const textareaRef = useRef<HTMLTextAreaElement>(null);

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

  // Review-related state
  const [reviews, setReviews] = useState<any[]>([]);
  const [newRating, setNewRating] = useState<number>(5);
  const [newText, setNewText] = useState<string>('');
  const [averageRating, setAverageRating] = useState<number>(0);
  const [myReview, setMyReview] = useState<{
    reviewer_email: string;
    timestamp: string;
    rating: number;
    text: string;
  } | null>(null);
  const [deletingReview, setDeletingReview] = useState(false);
  const isOwner = userEmail === ownerEmail;
  const [saving, setSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  // Effect hook to load budget data on mount and when slug or ownerEmail changes
  useEffect(() => {
    const token = sessionStorage.getItem('token');
    setIsSignedIn(!!token);

    if (token) {
      getUserData(token)
        .then((res) => setUserEmail(res.email))
        .catch(() => setUserEmail(null));
    }

    if (!budgetName || !ownerEmail) return;

    // First load data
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
          const avg = reviews.reduce((sum, r) => sum + r.rating, 0) / reviews.length;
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
      getMyReview(token, budgetName, ownerEmail)
        .then((res) => setMyReview(res.review))
        .catch(() => setMyReview(null));
    }

    // Only now set up socket
    const roomId = `${ownerEmail}:${budgetName}`;
    socket.connect();

    socket.emit('join_budget', {
      budget_name: budgetName,
      owner_email: ownerEmail,
    });


    socket.on('review_updated', async () => {
      try {
        const updated = await getReviews(budgetName, ownerEmail);
        setReviews(updated.reviews);
        const avg = updated.reviews.reduce((sum, r) => sum + r.rating, 0) / updated.reviews.length;
        setAverageRating(avg);
      } catch (err) {
        console.error("Failed to refresh reviews after update");
      }
    });

    socket.on('budget_updated', async () => {
      try {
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
      socket.emit('leave_room', roomId);
      socket.disconnect();
    };
  }, [slug, ownerEmail]);


  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'; // Reset height
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`; // Set to scroll height
    }
  }, [newText]);

  // Posting new review
  const handleReviewSubmit = async () => {
    const token = sessionStorage.getItem('token');
    if (!token || !budgetName || !ownerEmail || !newText.trim()) return;
    try {
      await addReview(token, budgetName, ownerEmail, newRating, newText);
      setNewText('');
      const updated = await getReviews(budgetName, ownerEmail);
      setReviews(updated.reviews);
      const avg = updated.reviews.reduce((sum, r) => sum + r.rating, 0) / updated.reviews.length;
      setAverageRating(avg);
      const myReview = await getMyReview(token, budgetName, ownerEmail);
      setMyReview(myReview.review);
    } catch (e) {
      console.error('Failed to post review', e);
    }
  };

  const handleSaveBudget = async () => {
    const token = sessionStorage.getItem('token');
    if (!token || !budgetName || !ownerEmail) return;
    setSaving(true);
    try {
      await savePublicBudget(token, budgetName, ownerEmail);
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000); // Temporary success message
    } catch (e) {
      console.error("Failed to save budget", e);
      alert("Could not save budget. Please try again.");
    } finally {
      setSaving(false);
    }
  };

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

              <KeywordsSection
                keywords={keywords}
                newKeywordsInput=""
                setNewKeywordsInput={() => {}}
                keywordError=""
                handleReplaceKeywords={() => {}}
                readonly={true}
              />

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
              />

              {/* Save budget button */}
              {isSignedIn && !isOwner && (
                <div className="mb-6">
                  <p className="text-xs text-gray-600 mb-2">
                    Attention! Only public parts of the budget will be saved. 
                  </p>
                  <button
                    onClick={handleSaveBudget}
                    disabled={saving}
                    className="px-4 py-2 bg-yellow-500 text-white rounded hover:bg-yellow-600 disabled:opacity-50"
                  >
                    {saving ? 'Saving...' : 'Save Budget'}
                  </button>
                  {saveSuccess && (
                    <p className="text-green-600 text-sm mt-1">Budget saved to your account!</p>
                  )}
                </div>
              )}

              {/* Reviews section */}
              <div className="mb-10">
                <h2 className="text-xl font-semibold mb-2">Reviews</h2>
                <p className="mb-2 text-sm text-gray-600">Average rating: {averageRating.toFixed(1)} / 5</p>
                
                {isSignedIn && !isOwner && (
                  <div className="mb-4">
                    {/* Display current user's review if it exists */}
                    {myReview && (
                      <div className="relative border border-gray-300 rounded p-4 mb-4 bg-white">
                        <h3 className="text-md font-semibold mb-1">Your Previous Review</h3>
                        <p className="text-sm text-gray-600 mb-1">Rating: {myReview.rating} / 5</p>
                        <p className="text-sm text-gray-700 whitespace-pre-wrap mb-2">{myReview.text}</p>
                        <span className="absolute top-2 right-2 text-xs text-gray-500">
                          {new Date(myReview.timestamp).toLocaleString()}
                        </span>
                        <button
                          onClick={async () => {
                            if (!confirm("Are you sure you want to delete your review?")) return;
                            setDeletingReview(true);
                            try {
                              const token = sessionStorage.getItem('token');
                              await deleteReview(token!, budgetName, ownerEmail!);
                              setMyReview(null);
                              setNewRating(1);
                              setNewText('');
                              const updated = await getReviews(budgetName, ownerEmail!);
                              setReviews(updated.reviews);
                              if (updated.reviews.length > 0) {
                                const avg = updated.reviews.reduce((sum, r) => sum + r.rating, 0) / updated.reviews.length;
                                setAverageRating(avg);
                              } else {
                                setAverageRating(0);
                              }
                            } catch (err) {
                              console.error(err);
                              alert("Failed to delete your review.");
                            } finally {
                              setDeletingReview(false);
                            }
                          }}
                          disabled={deletingReview}
                          className="absolute bottom-2 right-2 text-lg hover:text-red-600 cursor-pointer disabled:opacity-50"
                          title="Delete review"
                        >
                          🗑️
                        </button>
                      </div>
                    )}

                    {/* Review input form */}
                    <label className="block mb-1">Your rating:</label>
                    <select
                      className="border px-2 py-1 mb-2"
                      value={newRating}
                      onChange={(e) => setNewRating(Number(e.target.value))}
                    >
                      {[1, 2, 3, 4, 5].map((r) => (
                        <option key={r} value={r}>{r}</option>
                      ))}
                    </select>

                    <label className="block mb-1">Your review (max 1000 characters):</label>
                    <textarea
                      ref={textareaRef}
                      value={newText}
                      onChange={(e) => setNewText(e.target.value)}
                      className="w-full border px-2 py-1 overflow-hidden resize-none"
                      style={{ minHeight: '4rem' }} // Optional base height
                    />
                    <div className="flex justify-between items-center mt-2">
                      <button
                        onClick={handleReviewSubmit}
                        className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
                      >
                        POST
                      </button>
                      <span
                        className={`text-sm ${newText.length > 1000 ? 'text-red-500' : 'text-gray-500'}`}
                      >
                        {newText.length}/1000
                      </span>
                    </div>
                  </div>
                )}
                <h2 className="text-lg font-semibold mb-2"> All user reviews: </h2>

                {/* Display past reviews */}
                {reviews.length > 0 ? (
                  reviews.map((review, i) => (
                    <div key={i} className="mb-4 border rounded p-3 bg-white relative">
                      {/* Posted timestamp top-right */}
                      <span className="absolute top-2 right-2 text-xs text-gray-500">
                        {new Date(review.timestamp).toLocaleString()}
                      </span>

                      {/* Reviewer name and rating */}
                      <p className="text-sm text-gray-800 mb-1 font-semibold">
                        {review.reviewer} ({review.rating}/5)
                      </p>

                      {/* Auto-expanding read-only textarea */}
                      <textarea
                        readOnly
                        value={review.text}
                        className="w-full border rounded px-2 py-1 text-sm bg-gray-100 resize-none overflow-hidden"
                        rows={1}
                        ref={(el) => {
                          if (el) {
                            el.style.height = 'auto';
                            el.style.height = `${el.scrollHeight}px`;
                          }
                        }}
                      />
                    </div>
                  ))
                ) : (
                  <p className="text-gray-500">No reviews yet.</p>
                )}

              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
}
