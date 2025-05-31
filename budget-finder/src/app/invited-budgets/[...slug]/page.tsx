'use client';

import React, { useEffect, useState, useCallback } from 'react';
import { useParams, useSearchParams, useRouter } from 'next/navigation';
import { socket } from '@/utils/socket';
import Navbar from '@/components/Navbar';
import BudgetHeader from '@/components/budget/BudgetHeader';
import AmountSection from '@/components/budget/AmountSection';
import ExpenditureSection from '@/components/budget/ExpenditureSection';
import IncomeSection from '@/components/budget/IncomeSection';
import KeywordsSection from '@/components/budget/KeywordsSection';
import {
  getBudgetElementAmount,
  getBudgetElementsByParent,
  getIncomeSources,
  getKeywords,
  getLastUpdated,
  getBudgetElementStatusFromEmail,
  updateBudgetStatusAsEditor,
  updateBudgetElementStatusAsEditor,
  createBudgetElementAsEditor,
  updateBudgetElementAmountAsEditor,
  deleteBudgetElementAsEditor,
  replaceKeywordsAsEditor,
  addIncomeSourceAsEditor,
  deleteIncomeSourceAsEditor,
  updateLastUpdatedAsEditor,
} from '@/utils/api';

/**
 * BudgetPageInvited component displays a budget page for invited users.
 * It allows users to view and manage budget elements, income sources, and keywords.
 * It also provides functionality to update the budget status and last updated timestamp.
 * This component is designed for users who have been invited to view or edit a budget.
 */
export default function BudgetPageInvited() {
  const slug = useParams().slug as string[]; // Get the slug from the URL parameters
  const searchParams = useSearchParams(); // Get the search parameters from the URL
  const ownerEmail = searchParams.get('owner'); // Get the owner's email from the search parameters
  const role = searchParams.get('role'); // Get the user's role from the search parameters
  const router = useRouter(); // Router for client-side navigation

  const path = slug.join('/'); // Construct the path from the slug array
  const currentName = slug[slug.length - 1]; // The last part of the slug is the current budget element name
  const parentPath = slug.length > 1 ? slug.slice(0, -1).join('/') : null; // The parent path is everything except the last part of the slug
  const backPath = parentPath ? `/invited-budgets/${parentPath}?owner=${ownerEmail}&role=${role}` : '/budgets'; // The back path is the parent path or the root budgets page

  const [Other, setOther] = useState<number>(0); // The top level amount of the budget
  const [amount, setAmount] = useState(''); // State to manage the amount for a new budget element
  const [newTotal, setNewTotal] = useState(''); // State to manage the new total amount for an element
  const [elements, setElements] = useState<any[]>([]); // State to manage the list of budget elements
  const [expenditure, setExpenditure] = useState(''); // State to manage a new budget element
  const [incomeSources, setIncomeSources] = useState<{ source_name: string; amount: number }[]>([]); // State to manage income sources for the budget element
  const [incomeName, setIncomeName] = useState(''); // State to manage the name of a new income source
  const [incomeAmount, setIncomeAmount] = useState(''); // State to manage the amount of a new income sour
  const [keywords, setKeywords] = useState<string[]>([]); // State to manage the keywords associated with the budget
  const [newKeywordsInput, setNewKeywordsInput] = useState(''); // State to manage the input for new keywords
  const [keywordError, setKeywordError] = useState(''); // State to manage any error messages related to keywords
  const [lastUpdated, setLastUpdated] = useState<string | null>(null); // State to manage the last updated timestamp of the budget element
  const [budgetStatus, setBudgetStatus] = useState<'public' | 'private'>('private'); // State to manage the status of the budget
  const [elementStatus, setElementStatus] = useState<'public' | 'private'>('private'); // State to manage the status of a budget element
  const [statusError, setStatusError] = useState<string | null>(null); // State to manage any error messages related to the budget status
  const [elementError, setElementError] = useState(''); // State to manage any error messages related to budget elements

  const [loading, setLoading] = useState(true); // State to manage the loading state of the component

  const isReadonly = role !== 'editor'; // Determine if the user has read-only access based on their role

  // Function to fetch budget data from the API
  const fetchData = useCallback(async () => {
    const token = sessionStorage.getItem('token');
    if (!token || !slug[0] || !ownerEmail) return;
    try {
      const { amount } = await getBudgetElementAmount(token, slug[0], path, ownerEmail);
      setOther(amount);

      const { elements } = await getBudgetElementsByParent(token, slug[0], path, ownerEmail);
      setElements(elements);

      const { income_sources } = await getIncomeSources(token, slug[0], path, ownerEmail);
      setIncomeSources(income_sources);

      const { keywords } = await getKeywords(token, slug[0], ownerEmail);
      setKeywords(keywords);

      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
      setLastUpdated(last_updated);

      const { status } = await getBudgetElementStatusFromEmail(ownerEmail, slug[0], path);
      setElementStatus(status);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [slug, ownerEmail]); // Returns a new fetchData function only when slug, ownerEmail or path changes, ensure same function reference unless slug changes

  // Effect to fetch budget data when the component mounts or when the slug or ownerEmail changes
  useEffect(() => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token || !slug[0] || !ownerEmail) return;

    const roomId = `${ownerEmail}:${slug[0]}`; // The room Id for the socket connection

    fetchData(); // Fetch data
    socket.connect(); // Connect to the socket server

    // Join the socket room for real-time updates
    socket.emit('join_budget', {
        budget_name: slug[0],
        owner_email: ownerEmail,
    });

    socket.on('budget_updated', fetchData); // When socket event fires, refresh UI

    // Clean up the socket connection when the component unmounts
    return () => {
        socket.off('budget_updated', fetchData); // Remove the event listener
        socket.emit('leave_room', roomId); // Clean up on unmount
        socket.disconnect();
    };
  }, [slug, ownerEmail, fetchData]);

  // function to handle updating the last updated timestamp
  const handleUpdateTimestamp = async (token: string, budgetName: string) => {
    try {
      await updateLastUpdatedAsEditor(token, budgetName, ownerEmail); // Update the last updated timestamp
    } catch (err) {
      console.error('Failed to update timestamp:', err);
    }
  };

  // Function to sanitize the expenditure name by removing spaces and special characters
  const sanitizeName = (name: string) =>
    name.trim().replace(/\s+/g, '-').replace(/[^a-zA-Z0-9\-]/g, '');

  // Function to handle adding a new budget element
  const handleAddElement = async () => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token) return;

    const trimmed = sanitizeName(expenditure); // Sanitize the name
    const amt = parseFloat(amount); // Convert the amount to a float
    if (!trimmed || isNaN(amt)) return; // Check if the name and amount are valid

    // Check if the expenditure name already exists
    if (elements.some(el => el.name.toLowerCase() === trimmed.toLowerCase())) {
      setElementError('An expenditure with this name already exists.');
      return;
    }

    // Determine the child path based on the current path
    const childPath = path === slug[0] ? `${slug[0]}/${trimmed}` : `${path}/${trimmed}`;

    try {
      await createBudgetElementAsEditor(token, slug[0], ownerEmail, trimmed, amt, childPath, path); // Create a new budget element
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

  // Function to handle submitting the new total amount for the budget element
  const handleTotalSubmit = async () => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token) return;

    const parsed = parseFloat(newTotal); // Convert the new total amount to a float
    if (!isNaN(parsed)) {
      try {
        await updateBudgetElementAmountAsEditor(token, slug[0], ownerEmail, path, parsed); // Update the budget element amount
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
      await deleteBudgetElementAsEditor(token, slug[0], ownerEmail, childPath); // Delete the budget element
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

  // Function to handle replacing keywords for the budget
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
      await replaceKeywordsAsEditor(token, slug[0], ownerEmail, keywordArray); // Replace the keywords for the budget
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
      setKeywordError('Failed to update keywords. Please try again.');
    }
  };

  // Function to handle toggling the status of the budget element
  const handleToggleStatus = async () => {
    setStatusError(null); // Reset any previous status error
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token) return;
  
    // Toggle the status between 'public' and 'private'
    const newStatus = elementStatus === 'private' ? 'public' : 'private';
  
    try {
      await updateBudgetElementStatusAsEditor(token, slug[0], ownerEmail, path, newStatus); // Update the status of the budget element
      setElementStatus(newStatus);
  
      // Update the budget status if the current element is the top-level budget
      if (slug[0] === currentName) {
        await updateBudgetStatusAsEditor(token, slug[0], ownerEmail, newStatus); // Update the status of the budget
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
    } catch (err: any) {
      console.error(err);
      setStatusError(err.message || 'Failed to update status.'); // Set the error message if the update fails
    }
  };

  // Function to handle adding a new income source
  const handleAddIncomeSource = async () => {
    const token = sessionStorage.getItem('token'); // Get the token from session storage
    if (!token) return;
  
    const trimmed = incomeName.trim(); // Remove whitespeace from name
    const amt = parseFloat(incomeAmount); // Convert the income amount to a float
    if (!trimmed || isNaN(amt)) return;
  
    try {
      await addIncomeSourceAsEditor(token, slug[0], ownerEmail, path, trimmed, amt); // Add a new income source
      await handleUpdateTimestamp(token, slug[0]); // Update the last updated timestamp
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail); // Get the last updated timestamp
      setLastUpdated(last_updated);
      const {income_sources} = await getIncomeSources(token, slug[0], path, ownerEmail); // Fetch the updated list of income sources
      setIncomeSources(income_sources);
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
      await deleteIncomeSourceAsEditor(token, slug[0], ownerEmail, path, name); // Delete the income source
      await handleUpdateTimestamp(token, slug[0]); // Update the last updated timestamp
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail); // Get the last updated timestamp
      setLastUpdated(last_updated);
      const {income_sources} = await getIncomeSources(token, slug[0], path, ownerEmail); // Fetch the updated list of income sources
      setIncomeSources(income_sources);
  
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
              onClick={() => router.push(`/invited-budgets/${slug[0]}?owner=${encodeURIComponent(ownerEmail || '')}&role=${encodeURIComponent(role || '')}`)}
              className="mb-4 ml-4 text-blue-600 hover:underline"
            >
              ⬆ Back to top
            </button>
          )}

          {/* Budget header with name, last updated timestamp, and status */}
          <BudgetHeader
            currentName={currentName}
            lastUpdated={lastUpdated}
            elementStatus={elementStatus}
            handleToggleStatus={isReadonly ? () => {} : handleToggleStatus}
            statusError={statusError}
          />

          {/* Amount section to display and update the budgeted amount */}
          <AmountSection
            Other={Other}
            incomeSources={incomeSources}
            elements={elements}
            newTotal={newTotal}
            setNewTotal={isReadonly ? () => {} : setNewTotal}
            handleTotalSubmit={isReadonly ? () => {} : handleTotalSubmit}
            isRoot={slug[0] === currentName}
            readonly={isReadonly}
          />

          {/* Income section to add and manage income sources */}
          <IncomeSection
            incomeSources={incomeSources}
            incomeName={incomeName}
            setIncomeName={isReadonly ? () => {} : setIncomeName}
            incomeAmount={incomeAmount}
            setIncomeAmount={isReadonly ? () => {} : setIncomeAmount}
            handleAddIncomeSource={isReadonly ? () => {} : handleAddIncomeSource}
            handleDeleteIncomeSource={isReadonly ? () => {} : handleDeleteIncomeSource}
            readonly={isReadonly}
          />

          {/* Expenditure section to add and manage budget elements */}
          <ExpenditureSection
            elements={elements}
            expenditure={expenditure}
            setExpenditure={isReadonly ? () => {} : setExpenditure}
            amount={amount}
            setAmount={isReadonly ? () => {} : setAmount}
            handleAddElement={isReadonly ? () => {} : handleAddElement}
            elementError={elementError}
            handleDeleteElement={isReadonly ? () => {} : handleDeleteElement}
            readonly={isReadonly}
            ownerEmail={ownerEmail}
            role={role}
            basePath="invited-budgets"
          />

          {/* Keywords section to manage keywords for the budget */}
          <KeywordsSection
            keywords={keywords}
            newKeywordsInput={newKeywordsInput}
            setNewKeywordsInput={isReadonly ? () => {} : setNewKeywordsInput}
            keywordError={keywordError}
            handleReplaceKeywords={isReadonly ? () => {} : handleReplaceKeywords}
            readonly={isReadonly}
          />
        </div>
      )}
    </div>
  );
}