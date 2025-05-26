'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Navbar from '@/components/Navbar';
import BudgetHeader from '@/components/budget/BudgetHeader';
import AmountSection from '@/components/budget/AmountSection';
import ExpenditureSection from '@/components/budget/ExpenditureSection';
import IncomeSection from '@/components/budget/IncomeSection';
import KeywordsSection from '@/components/budget/KeywordsSection';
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

/**
 * This component is responsible for rendering the budget page, 
 * including the budget header, amount section, income section, expenditure section, and keywords section.
 * It fetches data from the server and manages the state of the budget page.
 */
export default function BudgetPage() {
  const { slug } = useParams(); // Extracting an array from the URL parameters
  const router = useRouter(); // Router for navigation

  const path = Array.isArray(slug) ? slug.join('/') : slug; // Extract the path from slug
  const currentName = Array.isArray(slug) ? slug[slug.length - 1] : slug; // Extract the current name from slug
  const parentPath = Array.isArray(slug) && slug.length > 1 ? slug.slice(0, -1).join('/') : null; // Extract the parent path from slug

  // State variables to manage the budget data and UI
  const [Other, setOther] = useState<number>(0); // The top level amount of the budget
  const [elements, setElements] = useState<any[]>([]); // State to manage the list of budget elements
  const [expenditure, setExpenditure] = useState(''); // State to manage a new budget element
  const [amount, setAmount] = useState(''); // State to manage the amount input for a new element
  const [newTotal, setNewTotal] = useState(''); // State to manage the new total amount for an element
  const [keywords, setKeywords] = useState<string[]>([]); // State to manage the keywords for the budget
  const [newKeywordsInput, setNewKeywordsInput] = useState(''); // State to manage the input for new keywords
  const [keywordError, setKeywordError] = useState(''); // State to manage any error messages related to keywords
  const [budgetStatus, setBudgetStatus] = useState<'public' | 'private'>('private'); // State to manage the status of the budget
  const [elementStatus, setElementStatus] = useState<'public' | 'private'>('private'); // State to manage the status of the budget element
  const [elementError, setElementError] = useState(''); // State to manage any error messages related to adding a new element
  const [incomeSources, setIncomeSources] = useState<{ source_name: string; amount: number }[]>([]); // State to manage income sources for the budget element
  const [incomeName, setIncomeName] = useState(''); // State to manage the name of a new income source
  const [incomeAmount, setIncomeAmount] = useState(''); // State to manage the amount of a new income source
  const [ownerEmail, setOwnerEmail] = useState(''); // State to manage the owner's email
  const [lastUpdated, setLastUpdated] = useState<string | null>(null); // State to manage the last updated timestamp of the budget

  const [loading, setLoading] = useState(true); // State to manage the loading state of the component

  const backPath = parentPath ? `/budgets/${parentPath}` : '/budgets'; // Create a back path for the back button

  // Fetching the budget data when the component mounts or when the slug changes
  useEffect(() => {
    // Fetching data from the server using the token stored in session storage
    const fetchData = async () => {
      const token = sessionStorage.getItem('token'); // Get the token from session storage
      if (!token || !slug || !slug[0]) return;

      try {
        const { email } = await getUserData(token);
        setOwnerEmail(email); 

        const { last_updated } = await getLastUpdated(token, slug[0], email);
        setLastUpdated(last_updated);

        const { amount } = await getBudgetElementAmount(token, slug[0], path, email);
        setOther(amount);

        const { elements } = await getBudgetElementsByParent(token, slug[0], path, email);
        setElements(elements);

        const { keywords } = await getKeywords(token, slug[0], email);
        setKeywords(keywords);

        const { status: budgetStatus } = await getBudgetStatus(token, slug[0]);
        setBudgetStatus(budgetStatus);

        const { status: elementStatus } = await getBudgetElementStatus(token, slug[0], path);
        setElementStatus(elementStatus);

        await fetchIncomeSources(token, email); // Fetch income sources
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false); // Set loading to false after all data is fetched
      }
    };
    fetchData(); // Call the fetchData function to get the budget data
  }, [slug]); // Fetch data when slug changes

  // Function to update the last updated timestamp of the budget
  const handleUpdateTimestamp = async (token: string, budgetName: string) => {
    try {
      await updateLastUpdated(token, budgetName); // Update the last updated timestamp
    } catch (err) {
      console.error('Failed to update timestamp:', err);
    }
  };

  // Function to fetch income sources
  const fetchIncomeSources = async (token: string, email: string) => {
    try {
      const { income_sources } = await getIncomeSources(token, slug[0], path, email); // Fetch income sources for the budget element
      setIncomeSources(income_sources); // Set the income sources state
    } catch (err) {
      console.error(err);
    }
  };

  // Function to sanitize the name of the expenditure
  // This function trims whitespace, replaces spaces with hyphens, and removes non-alphanumeric characters
  const sanitizeName = (name: string) =>
    name.trim().replace(/\s+/g, '-').replace(/[^a-zA-Z0-9\-]/g, '');

  // Function to handle adding a new budget element
  const handleAddElement = async () => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token) return;

    const trimmed = sanitizeName(expenditure); // Sanitize the name
    const amt = parseFloat(amount); // Parse the amount
    if (!trimmed || isNaN(amt)) return; // Check if the name and amount are valid

    // Check if the expenditure name already exists
    if (elements.some(el => el.name.toLowerCase() === trimmed.toLowerCase())) {
      setElementError('An expenditure with this name already exists.');
      return;
    }

    // Determine the child path based on the current path
    const childPath = path === slug[0] ? `${slug[0]}/${trimmed}` : `${path}/${trimmed}`;

    try {
      await createBudgetElement(token, slug[0], trimmed, amt, childPath, path); // Create a new budget element
      await handleUpdateTimestamp(token, slug[0]); // Update the last updated timestamp
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail); // Get the last updated timestamp
      setLastUpdated(last_updated);

      const { elements: updatedElements } = await getBudgetElementsByParent(token, slug[0], path, ownerEmail); // Fetch the updated list of budget elements
      setElements(updatedElements);
      
      // Socket event to notify other clients about the budget update
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });

      setExpenditure('');
      setAmount('');
      setElementError('');
    } catch (err) {
      console.error(err);
      setElementError('Failed to add expenditure. Try again.');
    }
  };

  // Function to handle updating the total amount of the budget
  const handleTotalSubmit = async () => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token) return;

    const parsed = parseFloat(newTotal); // Parse the new total amount
    if (!isNaN(parsed)) {
      try {
        await updateBudgetElementAmount(token, slug[0], path, parsed); // Update the budget element amount
        await handleUpdateTimestamp(token, slug[0]); // Update the last updated timestamp
        const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail); // Get the last updated timestamp
        setLastUpdated(last_updated);
        setOther(parsed);
        setNewTotal('');

        // Socket event to notify other clients about the budget update
        socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
      } catch (err) {
        console.error(err);
      }
    }
  };

  // Function to handle deleting a budget element
  const handleDeleteElement = async (childPath: string) => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token) return;

    try {
      await deleteBudgetElement(token, slug[0], childPath); // Delete the budget element
      await handleUpdateTimestamp(token, slug[0]); // Update the last updated timestamp
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail); // Get the last updated timestamp
      setLastUpdated(last_updated);
      setElements(elements.filter(el => el.path !== childPath));

      // Socket event to notify other clients about the budget update
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
    }
  };

  // Function to handle replacing keywords
  const handleReplaceKeywords = async () => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token) return;

    // Create an array of keywords from the input
    const keywordArray = newKeywordsInput
      .split(',') // Split by commas
      .map(k => k.trim()) // Trim whitespace
      .filter(k => k.length > 0); // Filter out empty keywords

    // Check if the number of keywords exceeds the limit
    if (keywordArray.length > 10) {
      setKeywordError('You can only have up to 10 keywords.');
      return;
    }

    try {
      await replaceKeywords(token, slug[0], keywordArray); // Replace the keywords for the budget
      await handleUpdateTimestamp(token, slug[0]); // Update the last updated timestamp
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail); // Get the last updated timestamp
      setLastUpdated(last_updated);
      setKeywords(keywordArray);
      setNewKeywordsInput('');
      setKeywordError('');

      // Socket event to notify other clients about the budget update
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
      alert('Failed to update keywords.');
    }
  };

  // Function to handle toggling the status of the budget element
  const handleToggleStatus = async () => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token) return;

    // Toggle the status between 'public' and 'private'
    const newStatus = elementStatus === 'private' ? 'public' : 'private';

    try {
      await updateBudgetElementStatus(token, slug[0], path, newStatus); // Update the status of the budget element
      setElementStatus(newStatus);

      // Update the budget status if the current element is the top-level budget
      if (slug[0] === currentName) {
        await updateBudgetStatus(token, slug[0], newStatus); // Update the status of the budget
        setBudgetStatus(newStatus);
      }

      // Fetch the updated list of budget elements
      const { elements: updatedElements } = await getBudgetElementsByParent(token, slug[0], path, ownerEmail);
      setElements(updatedElements);

      await handleUpdateTimestamp(token, slug[0]); // Update the last updated timestamp
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail); // Get the last updated timestamp
      setLastUpdated(last_updated);

      // Socket event to notify other clients about the budget update
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
      alert('Failed to update status.');
    }
  };

  // Function to handle adding a new income source
  const handleAddIncomeSource = async () => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token) return;

    const trimmed = incomeName.trim(); // Remove whitespeace from name
    const amt = parseFloat(incomeAmount); // Parse the amount
    if (!trimmed || isNaN(amt)) return;

    try {
      await addIncomeSource(token, slug[0], path, trimmed, amt); // Add a new income source
      await handleUpdateTimestamp(token, slug[0]); // Update the last updated timestamp
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail); // Get the last updated timestamp
      setLastUpdated(last_updated);
      await fetchIncomeSources(token, ownerEmail); // Fetch the updated list of income sources
      setIncomeName('');
      setIncomeAmount('');

      // Socket event to notify other clients about the budget update
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
    }
  };

  // Function to handle deleting an income source
  const handleDeleteIncomeSource = async (name: string) => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token) return;

    try {
      await deleteIncomeSource(token, slug[0], path, name); // Delete the income source
      await handleUpdateTimestamp(token, slug[0]); // Update the last updated timestamp
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail); // Get the last updated timestamp
      setLastUpdated(last_updated);
      await fetchIncomeSources(token, ownerEmail); // Fetch the updated list of income sources

      // Socket event to notify other clients about the budget update
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      {/* Navigation bar */}
      <Navbar />

      {/* Display loading message while fetching data */}
      {loading ? (
        <div className="flex-1 flex items-center justify-center text-gray-600 mt-20">
          Loading budget...
        </div>
      ) : (
        <div className="max-w-xl text-gray-700 w-full">

          {/* Back button to navigate to the previous page */}
          <button onClick={() => router.push(backPath)} className="mb-4 mt-5 text-blue-600 hover:underline">
            ⬅ Back
          </button>

          {/* Back to top button to navigate to the top page */}
          {slug[0] !== currentName && (
            <button
              onClick={() => router.push(`/budgets/${slug[0]}`)}
              className="mb-4 ml-4 text-blue-600 hover:underline"
            >
              ⬆ Back to top
            </button>
          )}

          {/* Budget header with title, last updated timestamp, and toggle status button */}
          <BudgetHeader
            currentName={currentName}
            lastUpdated={lastUpdated}
            elementStatus={elementStatus}
            handleToggleStatus={handleToggleStatus}
          />
          
          {/* Amount section to display and update the budgeted amount */}
          <AmountSection
            Other={Other}
            incomeSources={incomeSources}
            elements={elements}
            newTotal={newTotal}
            setNewTotal={setNewTotal}
            handleTotalSubmit={handleTotalSubmit}
            isRoot={slug[0] === currentName}
          />
          
          {/* Expenditure section to add and manage budget elements */}
          <IncomeSection
            incomeSources={incomeSources}
            incomeName={incomeName}
            setIncomeName={setIncomeName}
            incomeAmount={incomeAmount}
            setIncomeAmount={setIncomeAmount}
            handleAddIncomeSource={handleAddIncomeSource}
            handleDeleteIncomeSource={handleDeleteIncomeSource}
          />
          
          {/* Expenditure section to add and manage budget elements */}
          <ExpenditureSection
            elements={elements}
            expenditure={expenditure}
            setExpenditure={setExpenditure}
            amount={amount}
            setAmount={setAmount}
            handleAddElement={handleAddElement}
            elementError={elementError}
            handleDeleteElement={handleDeleteElement}
          />
          
          {/* Keywords section to manage keywords for the budget */}
          <KeywordsSection
            keywords={keywords}
            newKeywordsInput={newKeywordsInput}
            setNewKeywordsInput={setNewKeywordsInput}
            keywordError={keywordError}
            handleReplaceKeywords={handleReplaceKeywords}
          />
        </div>
      )}
    </div>
  );
}
