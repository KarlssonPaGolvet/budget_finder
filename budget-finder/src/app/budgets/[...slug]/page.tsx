'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import NavbarSignedIn from '@/components/NavbarSignedIn';
import {
  createBudgetElement,
  getBudgetElementsByParent,
  deleteBudgetElement,
  updateBudgetElementAmount,
  getBudgetElementAmount,
  getKeywords,
  replaceKeywords,
  getBudgetStatus,
  updateBudgetStatus,
  getBudgetElementStatus,
  updateBudgetElementStatus,
} from '@/utils/api';

// BudgetPage component renders a single budget view page.
// It shows the total amount, sub-budgets, keywords, and allows status toggling and editing functionality.
export default function BudgetPage() {
  const { slug } = useParams(); // Capture dynamic route parameters (used for nested budgets)
  const router = useRouter();

  // Holds total budget amount for the current category
  const [totalAmount, setTotalAmount] = useState<number>(0);

  // List of direct sub-elements (sub-categories) under this budget category
  const [elements, setElements] = useState<{ name: string; amount: number; status: string }[]>([]);

  // Used for creating a new sub-element
  const [category, setCategory] = useState('');
  const [amount, setAmount] = useState('');
  const [newTotal, setNewTotal] = useState('');

  // Keywords management for discoverability (only applies when budget is public)
  const [keywords, setKeywords] = useState<string[]>([]);
  const [newKeywordsInput, setNewKeywordsInput] = useState('');
  const [keywordError, setKeywordError] = useState('');

  // Visibility flags for the budget and this category (public/private)
  const [budgetStatus, setBudgetStatus] = useState<'public' | 'private'>('private');
  const [elementStatus, setElementStatus] = useState<'public' | 'private'>('private');
  const [elementError, setElementError] = useState('');

  const [loading, setLoading] = useState(true);

  // Path and hierarchy logic
  const path = Array.isArray(slug) ? slug.join('/') : slug;
  const currentName = Array.isArray(slug) ? slug[slug.length - 1] : slug;
  const parentPath = Array.isArray(slug) && slug.length > 1 ? slug.slice(0, -1).join('/') : null;

  // Initial data fetch: grabs total amount, children, keywords, and visibility status
  useEffect(() => {
    const fetchData = async () => {
      const token = localStorage.getItem('token');
      if (!token) return;

      try {
        const { amount } = await getBudgetElementAmount(token, slug[0], currentName);
        setTotalAmount(amount);

        const { elements } = await getBudgetElementsByParent(token, slug[0], currentName);
        setElements(elements);

        const { keywords } = await getKeywords(token, slug[0]);
        setKeywords(keywords);

        const { status: budgetStatus } = await getBudgetStatus(token, slug[0]);
        setBudgetStatus(budgetStatus);

        const { status: elementStatus } = await getBudgetElementStatus(token, slug[0], currentName);
        setElementStatus(elementStatus);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [slug]);

  // Adds a new sub-budget element under the current category
  // Prevents duplicates and ensures amount is valid
  const handleAddElement = async () => {
    const token = localStorage.getItem('token');
    if (!token) return;

    const trimmed = category.trim();
    const amt = parseFloat(amount);
    if (!trimmed || isNaN(amt)) return;

    if (elements.some(el => el.name.toLowerCase() === trimmed.toLowerCase())) {
      setElementError('A category with this name already exists.');
      return;
    }

    try {
      await createBudgetElement(token, slug[0], trimmed, amt, currentName);
      const { elements: updatedElements } = await getBudgetElementsByParent(token, slug[0], currentName);
      setElements(updatedElements);
      setCategory('');
      setAmount('');
      setElementError('');
    } catch (err) {
      console.error(err);
      setElementError('Failed to add category. Try again.');
    }
  };

  // Updates the budget's total amount to the new value entered by the user
  const handleTotalSubmit = async () => {
    const token = localStorage.getItem('token');
    if (!token) return;

    const parsed = parseFloat(newTotal);
    if (!isNaN(parsed)) {
      try {
        await updateBudgetElementAmount(token, slug[0], currentName, parsed);
        setTotalAmount(parsed);
        setNewTotal('');
      } catch (err) {
        console.error(err);
      }
    }
  };

  // Deletes a budget element and its children recursively
  const handleDeleteElement = async (elementName: string) => {
    const token = localStorage.getItem('token');
    if (!token) return;

    try {
      await deleteBudgetElement(token, slug[0], elementName);
      setElements(elements.filter(el => el.name !== elementName));
    } catch (err) {
      console.error(err);
    }
  };

  // Updates the keywords for this budget
  // Validates keyword count and formatting
  const handleReplaceKeywords = async () => {
    const token = localStorage.getItem('token');
    if (!token) return;

    const keywordArray = newKeywordsInput
      .split(',')
      .map(k => k.trim())
      .filter(k => k.length > 0);

    if (keywordArray.length > 10) {
      setKeywordError('You can only have up to 10 keywords.');
      return;
    }

    try {
      await replaceKeywords(token, slug[0], keywordArray);
      setKeywords(keywordArray);
      setNewKeywordsInput('');
      setKeywordError('');
    } catch (err) {
      console.error(err);
      alert('Failed to update keywords.');
    }
  };

  // Toggles visibility (public/private) of the current category
  // If it’s the top-level budget, also updates the entire budget’s visibility
  const handleToggleStatus = async () => {
    const token = localStorage.getItem('token');
    if (!token) return;

    const newStatus = elementStatus === 'private' ? 'public' : 'private';

    try {
      await updateBudgetElementStatus(token, slug[0], currentName, newStatus);
      setElementStatus(newStatus);

      if (slug[0] === currentName) {
        await updateBudgetStatus(token, slug[0], newStatus);
        setBudgetStatus(newStatus);
      }

      const { elements: updatedElements } = await getBudgetElementsByParent(token, slug[0], currentName);
      setElements(updatedElements);
    } catch (err) {
      console.error(err);
      alert('Failed to update status.');
    }
  };

  // Determines which page to go back to: parent category or budget overview
  const backPath = parentPath ? `/budgets/${parentPath}` : '/budgets';

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      <NavbarSignedIn />
      {loading ? (
        <div className="flex-1 flex items-center justify-center text-gray-600 mt-20">
          Loading budget...
        </div>
      ) : (
        <div className="max-w-xl text-gray-700 w-full">
          <button onClick={() => router.push(backPath)} className="mb-4 mt-5 text-blue-600 hover:underline">⬅ Back</button>
          <h1 className="text-3xl font-bold mb-2">Budget: {currentName}</h1>

          {/* Visibility Toggle Button */}
          <div className="mb-4">
            <button
              onClick={handleToggleStatus}
              className={`w-24 px-4 py-1 rounded text-white font-semibold transition-colors duration-200 ${
                elementStatus === 'public' ? 'bg-green-500 hover:bg-green-600' : 'bg-red-500 hover:bg-red-600'
              }`}
            >
              {elementStatus}
            </button>
          </div>

          {/* Total Budget Amount Section */}
          <div className="mb-4">
            <label className="block mb-1 font-medium">Total Amount:</label>
            <div className="flex items-center gap-2">
              <input
                type="number"
                value={newTotal}
                placeholder={totalAmount.toString()}
                onChange={(e) => setNewTotal(e.target.value)}
                className="border px-3 py-1 rounded w-full"
              />
              <button
                onClick={handleTotalSubmit}
                className="bg-blue-500 text-white px-3 py-1 rounded hover:bg-blue-600"
              >
                Update
              </button>
            </div>
            <p className={`text-sm mt-1 ${
              totalAmount - elements.reduce((sum, el) => sum + el.amount, 0) < 0
                ? 'text-red-500'
                : 'text-green-500'
            }`}>
              Remaining: ${(totalAmount - elements.reduce((sum, el) => sum + el.amount, 0)).toFixed(2)}
            </p>
          </div>

          {/* Add New Sub-Budget */}
          <div className="mb-6">
            <h2 className="text-xl font-semibold mb-2">Add Category</h2>
            <input
              type="text"
              placeholder="Category"
              value={category}
              onChange={e => {
                setCategory(e.target.value);
                setElementError('');
              }}
              className="border px-3 py-1 mr-2 rounded"
            />
            <input
              type="number"
              placeholder="Amount"
              value={amount}
              onChange={e => setAmount(e.target.value)}
              className="border px-3 py-1 mr-2 rounded"
            />
            <button
              onClick={handleAddElement}
              className="bg-green-500 text-white px-4 py-1 rounded hover:bg-green-600"
            >
              Add
            </button>
            {elementError && <p className="text-red-500 text-xs mt-2">{elementError}</p>}
          </div>

          {/* Sub-Budgets Display */}
          {elements.length > 0 && (
            <div className="mb-6">
              <h2 className="text-lg font-semibold mb-2">Sub-Budgets</h2>
              <ul>
                {elements.map((el, i) => (
                  <li key={i} className="mb-2 flex justify-between items-center">
                    <div>
                      <Link href={`/budgets/${path}/${el.name}`} className="text-blue-500 hover:underline">
                        {el.name} (${el.amount})
                      </Link>
                      <span className={`ml-2 text-sm font-medium ${el.status === 'public' ? 'text-green-600' : 'text-red-600'}`}>
                        [{el.status}]
                      </span>
                    </div>
                    <button
                      onClick={() => handleDeleteElement(el.name)}
                      className="text-red-500 hover:text-red-700 ml-2"
                    >
                      🗑️
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Keywords Section */}
          <div className="mb-6">
            <h2 className="text-xl font-semibold mb-2 flex items-center gap-2">
              Keywords
              <span className="relative">
                <span className="group w-5 h-5 flex items-center justify-center rounded-full bg-gray-300 text-xs font-bold text-gray-700 cursor-default">
                  i
                  <div className="absolute bottom-full mb-2 w-60 p-2 text-xs bg-white text-gray-700 border rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity duration-200 z-10 pointer-events-none">
                    When your budget is public, keywords help others discover it.
                    You can add up to 10 keywords. Separate them with commas.
                  </div>
                </span>
              </span>
            </h2>

            {keywords.length > 0 ? (
              <p className="mb-2">Current: <span className="text-gray-800">{keywords.join(', ')}</span></p>
            ) : (
              <p className="mb-2 text-gray-500">No keywords set.</p>
            )}

            <input
              type="text"
              placeholder="Comma-separated (e.g. travel, food)"
              value={newKeywordsInput}
              onChange={(e) => {
                const input = e.target.value;
                setNewKeywordsInput(input);

                const keywordArray = input
                  .split(',')
                  .map(k => k.trim())
                  .filter(k => k.length > 0);

                if (keywordArray.length > 10) {
                  setKeywordError('You can only have up to 10 keywords.');
                } else {
                  setKeywordError('');
                }
              }}
              className="border px-3 py-1 rounded w-full mb-1"
            />

            {keywordError && <p className="text-red-500 text-xs mb-2">{keywordError}</p>}

            <button
              onClick={handleReplaceKeywords}
              disabled={!!keywordError}
              className={`px-4 py-1 rounded text-white ${
                keywordError ? 'bg-purple-300 cursor-not-allowed' : 'bg-purple-500 hover:bg-purple-600'
              }`}
            >
              Replace Keywords
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
