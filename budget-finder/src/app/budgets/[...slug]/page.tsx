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
  addIncomeSource,
  getIncomeSources,
  deleteIncomeSource,
} from '@/utils/api';

// BudgetPage component renders a single budget view page.
// It displays the current expenditure's amount, sub-elements, income sources,
// keywords, and visibility status, with tools for editing and interaction.
export default function BudgetPage() {
  const { slug } = useParams(); // Capture dynamic route parameters
  const router = useRouter();

  // Money from previously allocated to this element
  const [Other, setOther] = useState<number>(0);

  // List of direct sub-elements under this expenditure
  const [elements, setElements] = useState<{ name: string; amount: number; path: string; parent_path: string | null; status: string }[]>([]);

  // State for adding a new expenditure
  const [expenditure, setExpenditure] = useState('');
  const [amount, setAmount] = useState('');
  const [newTotal, setNewTotal] = useState('');

  // Keyword input and validation
  const [keywords, setKeywords] = useState<string[]>([]);
  const [newKeywordsInput, setNewKeywordsInput] = useState('');
  const [keywordError, setKeywordError] = useState('');

  // Visibility status (public/private) for the budget and current element
  const [budgetStatus, setBudgetStatus] = useState<'public' | 'private'>('private');
  const [elementStatus, setElementStatus] = useState<'public' | 'private'>('private');
  const [elementError, setElementError] = useState('');

  // Loading state for initial fetch
  const [loading, setLoading] = useState(true);

  // Income source management
  const [incomeSources, setIncomeSources] = useState<{ source_name: string; amount: number }[]>([]);
  const [incomeName, setIncomeName] = useState('');
  const [incomeAmount, setIncomeAmount] = useState('');

  // Routing helpers
  const path = Array.isArray(slug) ? slug.join('/') : slug;
  const currentName = Array.isArray(slug) ? slug[slug.length - 1] : slug;
  const parentPath = Array.isArray(slug) && slug.length > 1 ? slug.slice(0, -1).join('/') : null;

  // Fetch initial data on mount
  useEffect(() => {
    const fetchData = async () => {
      const token = localStorage.getItem('token');
      if (!token) return;

      try {
        // Get current element amount
        const { amount } = await getBudgetElementAmount(token, slug[0], path);
        setOther(amount);

        // Get sub-elements
        const { elements } = await getBudgetElementsByParent(token, slug[0], path);
        setElements(elements);

        // Get keywords
        const { keywords } = await getKeywords(token, slug[0]);
        setKeywords(keywords);

        // Get visibility status
        const { status: budgetStatus } = await getBudgetStatus(token, slug[0]);
        setBudgetStatus(budgetStatus);

        const { status: elementStatus } = await getBudgetElementStatus(token, slug[0], path);
        setElementStatus(elementStatus);

        // Get income sources
        await fetchIncomeSources(token);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [slug]);

  // Fetch all income sources for this expenditure
  const fetchIncomeSources = async (token: string) => {
    try {
      const { income_sources } = await getIncomeSources(token, slug[0], path);
      setIncomeSources(income_sources);
    } catch (err) {
      console.error(err);
    }
  };

  // Sanitize the name of the expenditure to be URL-friendly
  const sanitizeName = (name: string) =>
    name.trim().replace(/\s+/g, '-').replace(/[^a-zA-Z0-9\-]/g, '');

  // Add a new child expenditure under the current element
  const handleAddElement = async () => {
    const token = localStorage.getItem('token');
    if (!token) return;

    const trimmed = sanitizeName(expenditure);
    const amt = parseFloat(amount);
    if (!trimmed || isNaN(amt)) return;

    if (elements.some(el => el.name.toLowerCase() === trimmed.toLowerCase())) {
      setElementError('An expenditure with this name already exists.');
      return;
    }

    // Create full path for the new element
    const childPath = path === slug[0] ? `${slug[0]}/${trimmed}` : `${path}/${trimmed}`;
    const parentPathToSend = path;  // This should never be null because it's at least the budget name

    try {
      await createBudgetElement(token, slug[0], trimmed, amt, childPath, parentPathToSend);
      const { elements: updatedElements } = await getBudgetElementsByParent(token, slug[0], path);
      setElements(updatedElements);
      setExpenditure('');
      setAmount('');
      setElementError('');
    } catch (err) {
      console.error(err);
      setElementError('Failed to add expenditure. Try again.');
    }
  };


  // Update the money from previously for the current element
  const handleTotalSubmit = async () => {
    const token = localStorage.getItem('token');
    if (!token) return;

    const parsed = parseFloat(newTotal);
    if (!isNaN(parsed)) {
      try {
        await updateBudgetElementAmount(token, slug[0], path, parsed);
        setOther(parsed);
        setNewTotal('');
      } catch (err) {
        console.error(err);
      }
    }
  };

  // Delete a child element from the current expenditure
  const handleDeleteElement = async (childPath: string) => {
    const token = localStorage.getItem('token');
    if (!token) return;

    try {
      await deleteBudgetElement(token, slug[0], childPath);
      setElements(elements.filter(el => el.path !== childPath));
    } catch (err) {
      console.error(err);
    }
  };

  // Replace all keywords for this budget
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

  // Toggle visibility of the current element (and root budget if needed)
  const handleToggleStatus = async () => {
    const token = localStorage.getItem('token');
    if (!token) return;

    const newStatus = elementStatus === 'private' ? 'public' : 'private';

    try {
      await updateBudgetElementStatus(token, slug[0], path, newStatus);
      setElementStatus(newStatus);

      if (slug[0] === currentName) {
        await updateBudgetStatus(token, slug[0], newStatus);
        setBudgetStatus(newStatus);
      }

      const { elements: updatedElements } = await getBudgetElementsByParent(token, slug[0], path);
      setElements(updatedElements);
    } catch (err) {
      console.error(err);
      alert('Failed to update status.');
    }
  };

  // Add a new income source for the current budget element
  const handleAddIncomeSource = async () => {
    const token = localStorage.getItem('token');
    if (!token) return;

    const trimmed = incomeName.trim();
    const amt = parseFloat(incomeAmount);
    if (!trimmed || isNaN(amt)) return;

    try {
      await addIncomeSource(token, slug[0], path, trimmed, amt);
      await fetchIncomeSources(token);
      setIncomeName('');
      setIncomeAmount('');
    } catch (err) {
      console.error(err);
    }
  };

  // Delete an existing income source
  const handleDeleteIncomeSource = async (name: string) => {
    const token = localStorage.getItem('token');
    if (!token) return;

    try {
      await deleteIncomeSource(token, slug[0], path, name);
      await fetchIncomeSources(token);
    } catch (err) {
      console.error(err);
    }
  };

  // Determine where to navigate back (parent or overview)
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
          {/* Back Navigation */}
          <button onClick={() => router.push(backPath)} className="mb-4 mt-5 text-blue-600 hover:underline">
            ⬅ Back
          </button>

          {/* Back to top button */}
          {slug[0] !== currentName && (
            <button
              onClick={() => router.push(`/budgets/${slug[0]}`)}
              className="mb-4 ml-4 text-blue-600 hover:underline"
            >
              ⬆ Back to top
            </button>
          )}

          {/* Header */}
          <h1 className="text-3xl font-bold mb-2">Budget: {currentName}</h1>

          {/* Visibility Toggle */}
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

          {/* Money from previously */}
          <div className="mb-4">
            <label className="block mb-1 font-medium">
              {slug[0] === currentName ? 'Money from previously:' : 'Budgeted amount:'}
            </label>
            <div className="flex items-center gap-2">
              <input
                type="number"
                value={newTotal}
                placeholder={Other.toString()}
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
              Other + incomeSources.reduce((sum, src) => sum + src.amount, 0) - elements.reduce((sum, el) => sum + el.amount, 0) < 0
                ? 'text-red-500'
                : 'text-green-500'
            }`}>
              Remaining: ${
                (
                  Other +
                  incomeSources.reduce((sum, src) => sum + src.amount, 0) -
                  elements.reduce((sum, el) => sum + el.amount, 0)
                ).toFixed(2)
              }
            </p>
          </div>

          {/* Income Sources Section */}
          <div className="mb-6">
            <h2 className="text-xl font-semibold mb-2">Income Sources</h2>
            <input
              type="text"
              placeholder="Source Name"
              value={incomeName}
              onChange={(e) => setIncomeName(e.target.value)}
              className="border px-3 py-1 mr-2 rounded"
            />
            <input
              type="number"
              placeholder="Amount"
              value={incomeAmount}
              onChange={(e) => setIncomeAmount(e.target.value)}
              className="border px-3 py-1 mr-2 rounded"
            />
            <button
              onClick={handleAddIncomeSource}
              className="bg-blue-500 text-white px-4 py-1 rounded hover:bg-blue-600"
            >
              Add Income
            </button>

            <ul className="mt-3">
              {incomeSources.map((src, i) => (
                <li key={i} className="flex justify-between items-center">
                  <span>{src.source_name}: ${src.amount}</span>
                  <button
                    onClick={() => handleDeleteIncomeSource(src.source_name)}
                    className="text-red-500 hover:text-red-700"
                  >
                    🗑️
                  </button>
                </li>
              ))}
            </ul>
          </div>

          {/* Add Expenditure */}
          <div className="mb-6">
            <h2 className="text-xl font-semibold mb-2">Add Expenditure</h2>
            <input
              type="text"
              placeholder="Expenditure"
              value={expenditure}
              onChange={e => {
                setExpenditure(e.target.value);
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

          {/* Expenditure Display */}
          {elements.length > 0 && (
            <div className="mb-6">
              <h2 className="text-lg font-semibold mb-2">Expenditures</h2>
              <ul>
                {elements.map((el, i) => (
                  <li key={i} className="mb-2 flex justify-between items-center">
                    <div>
                      <Link href={`/budgets/${el.path}`} className="text-blue-500 hover:underline">
                        {el.name} (${el.amount})
                      </Link>
                      <span className={`ml-2 text-sm font-medium ${el.status === 'public' ? 'text-green-600' : 'text-red-600'}`}>
                        [{el.status}]
                      </span>
                    </div>
                    <button
                      onClick={() => handleDeleteElement(el.path)}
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
