'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import NavbarSignedIn from '@/components/NavbarSignedIn';
import {
  getUserData,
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
  updateLastUpdated,
  getLastUpdated,
} from '@/utils/api';
import { socket } from '@/utils/socket';

export default function BudgetPage() {
  // Get the dynamic URL parameter "slug" which is an array representing the path in budget hierarchy
  const { slug } = useParams();
  const router = useRouter();

  // Convert slug array to a string path and extract current element name
  const path = Array.isArray(slug) ? slug.join('/') : slug;
  const currentName = Array.isArray(slug) ? slug[slug.length - 1] : slug;
  // Parent path for navigation, null if at top level
  const parentPath = Array.isArray(slug) && slug.length > 1 ? slug.slice(0, -1).join('/') : null;

  // States for budget data and UI management
  const [Other, setOther] = useState<number>(0); // Budget amount or "money from previously"
  const [elements, setElements] = useState<any[]>([]); // Child budget elements (expenditures)
  const [expenditure, setExpenditure] = useState(''); // Input for new expenditure name
  const [amount, setAmount] = useState(''); // Input for new expenditure amount
  const [newTotal, setNewTotal] = useState(''); // Input to update budget total
  const [keywords, setKeywords] = useState<string[]>([]); // Keywords for the budget
  const [newKeywordsInput, setNewKeywordsInput] = useState(''); // Input for new keywords comma-separated
  const [keywordError, setKeywordError] = useState(''); // Validation error for keywords input
  const [budgetStatus, setBudgetStatus] = useState<'public' | 'private'>('private'); // Budget visibility
  const [elementStatus, setElementStatus] = useState<'public' | 'private'>('private'); // Current element visibility
  const [elementError, setElementError] = useState(''); // Error message when adding new element
  const [loading, setLoading] = useState(true); // Loading state to show spinner/message
  const [incomeSources, setIncomeSources] = useState<{ source_name: string; amount: number }[]>([]); // Income sources array
  const [incomeName, setIncomeName] = useState(''); // Input for new income source name
  const [incomeAmount, setIncomeAmount] = useState(''); // Input for new income source amount
  const [ownerEmail, setOwnerEmail] = useState(''); // Logged-in user email (owner of the budget)
  const [lastUpdated, setLastUpdated] = useState<string | null>(null);

  // Load initial budget data on component mount or when slug changes
  useEffect(() => {
    const fetchData = async () => {
      const token = sessionStorage.getItem('token');
      if (!token || !slug || !slug[0]) return; // Require token and slug

      try {
        // Fetch logged in user's email (owner)
        const { email } = await getUserData(token);
        setOwnerEmail(email);

        const { last_updated } = await getLastUpdated(token, slug[0], email);
        setLastUpdated(last_updated);

        // Fetch budget amount for the current path
        const { amount } = await getBudgetElementAmount(token, slug[0], path, email);
        setOther(amount);

        // Fetch child elements (expenditures) under current path
        const { elements } = await getBudgetElementsByParent(token, slug[0], path, email);
        setElements(elements);

        // Fetch budget keywords
        const { keywords } = await getKeywords(token, slug[0], email);
        setKeywords(keywords);

        // Fetch overall budget status (public/private)
        const { status: budgetStatus } = await getBudgetStatus(token, slug[0]);
        setBudgetStatus(budgetStatus);

        // Fetch current element's visibility status
        const { status: elementStatus } = await getBudgetElementStatus(token, slug[0], path);
        setElementStatus(elementStatus);

        // Fetch income sources for this budget element
        await fetchIncomeSources(token, email);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false); // Finished loading data
      }
    };

    fetchData();
  }, [slug]);

  const updateTimestamp = async (token: string, budgetName: string) => {
    try {
      await updateLastUpdated(token, budgetName);
    } catch (err) {
      console.error('Failed to update timestamp:', err);
    }
  };

  // Helper to fetch income sources and update state
  const fetchIncomeSources = async (token: string, email: string) => {
    try {
      const { income_sources } = await getIncomeSources(token, slug[0], path, email);
      setIncomeSources(income_sources);
    } catch (err) {
      console.error(err);
    }
  };

  // Sanitize input names: remove unwanted characters, replace spaces with dashes
  const sanitizeName = (name: string) =>
    name.trim().replace(/\s+/g, '-').replace(/[^a-zA-Z0-9\-]/g, '');

  // Handler to add a new expenditure element to the budget
  const handleAddElement = async () => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    const trimmed = sanitizeName(expenditure);
    const amt = parseFloat(amount);
    if (!trimmed || isNaN(amt)) return; // Validate inputs

    // Check for duplicate expenditure names (case insensitive)
    if (elements.some(el => el.name.toLowerCase() === trimmed.toLowerCase())) {
      setElementError('An expenditure with this name already exists.');
      return;
    }

    // Compute the new child's path in hierarchy
    const childPath = path === slug[0] ? `${slug[0]}/${trimmed}` : `${path}/${trimmed}`;
    const parentPathToSend = path;

    try {
      // Call API to create new budget element
      await createBudgetElement(token, slug[0], trimmed, amt, childPath, parentPathToSend);
      await updateTimestamp(token, slug[0]);
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
      setLastUpdated(last_updated);
      // Fetch updated child elements list
      const { elements: updatedElements } = await getBudgetElementsByParent(token, slug[0], path, ownerEmail);
      setElements(updatedElements);
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
      setExpenditure('');
      setAmount('');
      setElementError('');
    } catch (err) {
      console.error(err);
      setElementError('Failed to add expenditure. Try again.');
    }
  };

  // Handler to update the budget element's total amount
  const handleTotalSubmit = async () => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    const parsed = parseFloat(newTotal);
    if (!isNaN(parsed)) {
      try {
        await updateBudgetElementAmount(token, slug[0], path, parsed);
        await updateTimestamp(token, slug[0]);
        const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
        setLastUpdated(last_updated);
        setOther(parsed);
        setNewTotal('');
        socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
      } catch (err) {
        console.error(err);
      }
    }
  };

  // Handler to delete a budget element by its path
  const handleDeleteElement = async (childPath: string) => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    try {
      await deleteBudgetElement(token, slug[0], childPath);
      await updateTimestamp(token, slug[0]);
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
      setLastUpdated(last_updated);
      // Remove element from local state after deletion
      setElements(elements.filter(el => el.path !== childPath));
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
    }
  };

  // Handler to replace keywords on the budget
  const handleReplaceKeywords = async () => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    // Convert input string to array of keywords, trimming spaces
    const keywordArray = newKeywordsInput
      .split(',')
      .map(k => k.trim())
      .filter(k => k.length > 0);

    // Limit max number of keywords to 10
    if (keywordArray.length > 10) {
      setKeywordError('You can only have up to 10 keywords.');
      return;
    }

    try {
      await replaceKeywords(token, slug[0], keywordArray);
      await updateTimestamp(token, slug[0]);
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
      setLastUpdated(last_updated);
      setKeywords(keywordArray);
      setNewKeywordsInput('');
      setKeywordError('');
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
      alert('Failed to update keywords.');
    }
  };

  // Toggle visibility status (public/private) of current element and possibly the entire budget if at top level
  const handleToggleStatus = async () => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    const newStatus = elementStatus === 'private' ? 'public' : 'private';

    try {
      // Update element visibility status in backend
      await updateBudgetElementStatus(token, slug[0], path, newStatus);
      setElementStatus(newStatus);

      // If current element is the root budget, update budget status too
      if (slug[0] === currentName) {
        await updateBudgetStatus(token, slug[0], newStatus);
        setBudgetStatus(newStatus);
      }

      // Refresh child elements after status change
      const { elements: updatedElements } = await getBudgetElementsByParent(token, slug[0], path, ownerEmail);
      setElements(updatedElements);
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
      alert('Failed to update status.');
    }
  };

  // Add a new income source to this budget element
  const handleAddIncomeSource = async () => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    const trimmed = incomeName.trim();
    const amt = parseFloat(incomeAmount);
    if (!trimmed || isNaN(amt)) return;

    try {
      await addIncomeSource(token, slug[0], path, trimmed, amt);
      await updateTimestamp(token, slug[0]);
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
      setLastUpdated(last_updated);
      await fetchIncomeSources(token, ownerEmail); // Refresh income sources list
      setIncomeName('');
      setIncomeAmount('');
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
    }
  };

  // Delete an income source by name
  const handleDeleteIncomeSource = async (name: string) => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    try {
      await deleteIncomeSource(token, slug[0], path, name);
      await updateTimestamp(token, slug[0]);
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
      setLastUpdated(last_updated);
      await fetchIncomeSources(token, ownerEmail); // Refresh after deletion
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
    }
  };

  // Path to navigate back to parent budget or to budgets list if at top level
  const backPath = parentPath ? `/budgets/${parentPath}` : '/budgets';

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      {/* Show signed-in navbar */}
      <NavbarSignedIn />

      {/* Show loading message or the full budget page */}
      {loading ? (
        <div className="flex-1 flex items-center justify-center text-gray-600 mt-20">
          Loading budget...
        </div>
      ) : (
        <div className="max-w-xl text-gray-700 w-full">
          {/* Back navigation button */}
          <button onClick={() => router.push(backPath)} className="mb-4 mt-5 text-blue-600 hover:underline">
            ⬅ Back
          </button>

          {/* If not at root budget, show button to go back to top level */}
          {slug[0] !== currentName && (
            <button
              onClick={() => router.push(`/budgets/${slug[0]}`)}
              className="mb-4 ml-4 text-blue-600 hover:underline"
            >
              ⬆ Back to top
            </button>
          )}

          {/* Display current budget element name and when budget was last updated in local time */}
          <div className="flex justify-between items-end mb-2">
            <h1 className="text-3xl font-bold">Budget: {currentName}</h1>
            {lastUpdated && (
              <span className="text-sm text-gray-500 ml-4 whitespace-nowrap">
                Last updated: {new Date(lastUpdated).toLocaleString()}
              </span>
            )}
          </div>

          {/* Button to toggle visibility status of element */}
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

          {/* Section to view and update the budgeted amount or money from previously */}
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

            {/* Display remaining amount: Other + Income - Expenditures with color coding */}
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

          {/* Section to add and list income sources */}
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

            {/* List of income sources with delete buttons */}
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

          {/* Section to add a new expenditure */}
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
            {/* Show error if expenditure name duplicate or failed to add */}
            {elementError && <p className="text-red-500 text-xs mt-2">{elementError}</p>}
          </div>

          {/* List of existing expenditures with links and delete buttons */}
          {elements.length > 0 && (
            <div className="mb-6">
              <h2 className="text-lg font-semibold mb-2">Expenditures</h2>
              <ul>
                {elements.map((el, i) => (
                  <li key={i} className="mb-2 flex justify-between items-center">
                    <div>
                      {/* Link to child budget element */}
                      <Link href={`/budgets/${el.path}`} className="text-blue-500 hover:underline">
                        {el.name} (${el.amount})
                      </Link>
                      {/* Status badge */}
                      <span className={`ml-2 text-sm font-medium ${el.status === 'public' ? 'text-green-600' : 'text-red-600'}`}>
                        [{el.status}]
                      </span>
                    </div>
                    {/* Delete button */}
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

          {/* Keywords management section */}
          <div className="mb-6">
            <h2 className="text-xl font-semibold mb-2 flex items-center gap-2">
              Keywords
              {/* Tooltip info icon */}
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

            {/* Display current keywords or placeholder if none */}
            {keywords.length > 0 ? (
              <p className="mb-2">Current: <span className="text-gray-800">{keywords.join(', ')}</span></p>
            ) : (
              <p className="mb-2 text-gray-500">No keywords set.</p>
            )}

            {/* Input field for new keywords */}
            <input
              type="text"
              placeholder="Comma-separated (e.g. travel, food)"
              value={newKeywordsInput}
              onChange={(e) => {
                const input = e.target.value;
                setNewKeywordsInput(input);

                // Validate max 10 keywords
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

            {/* Show keyword validation error */}
            {keywordError && <p className="text-red-500 text-xs mb-2">{keywordError}</p>}

            {/* Button to submit keyword changes */}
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
