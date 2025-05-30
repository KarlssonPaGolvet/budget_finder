'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Navbar from '@/components/Navbar';
import { 
  createBudget, 
  getBudgets, 
  deleteBudget, 
  getBudgetStatus,
  getSavedBudgets,
  deleteSavedBudget,
  saveFromSnapshot,
  getSavedBudget,
  getViewerBudgets,
  getEditorBudgets,
  leaveAsViewer,
  leaveAsEditor,
 } from '@/utils/api';

// Defines the shape of a budget object with its name and status
interface NamedBudget {
  name: string;
  status: 'public' | 'private';
}

/**
 * BudgetsPage component displays the user's budgets
 * It allows creating, deleting, and viewing budgets.
 * It also includes functionality to save budgets and copy them. 
 */
export default function BudgetsPage() {
  // State to hold the list of budgets
  const [budgets, setBudgets] = useState<NamedBudget[]>([]);
  // State to hold error messages for user feedback
  const [error, setError] = useState<string | null>(null);
  // State controlling visibility of the "create budget" input form
  const [showInput, setShowInput] = useState(false);
  // State for input field value of the new budget name
  const [inputValue, setInputValue] = useState('');
  // State to track loading status while fetching budgets
  const [loading, setLoading] = useState(true);
  // State to hold saved budgets 
  const [savedBudgets, setSavedBudgets] = useState<any[]>([]);

  // State to control visibility of the save modal
  const [showSaveModal, setShowSaveModal] = useState(false);
  // State to hold the name for the new budget to be saved 
  const [newBudgetName, setNewBudgetName] = useState(''); 
  // State to hold the budget that is being copied
  const [budgetToCopy, setBudgetToCopy] = useState<any | null>(null); 
  // State to trigger re-fetching of budgets when updated
  const [refreshFlag, setRefreshFlag] = useState(0); 
  // State to hold error messages specific to the save modal
  const [modalError, setModalError] = useState<string | null>(null); 

  const [viewerBudgets, setViewerBudgets] = useState<[string, string][]>([]);
  const [editorBudgets, setEditorBudgets] = useState<[string, string][]>([]);

  // Router for navigation
  const router = useRouter(); 

  // Effect to fetch user's budgets when the component mounts or refreshFlag changes
  useEffect(() => {
    setLoading(true); // Start loading state
    // Function to fetch budgets from the API
    const fetchUserBudgets = async () => {
      const token = sessionStorage.getItem('token'); // Get user auth token from sessionStorage
      if (!token) {
        setError('Authentication token is required.'); // Show error if no token
        setLoading(false); // Stop loading since we cannot fetch without auth
        return;
      }

      try {
        // Fetch budget names from API
        const { budgets: budgetNames } = await getBudgets(token);
        // For each budget, also fetch its visibility status (public/private)
        const detailedBudgets: NamedBudget[] = await Promise.all(
          budgetNames.map(async (name) => {
            try {
              const { status } = await getBudgetStatus(token, name); // Fetch budget status
              return { name, status };
            } catch {
              // Default to private if status fetching fails
              return { name, status: 'private' };
            }
          })
        );
        setBudgets(detailedBudgets); // Update state with detailed budgets
        const saved = await getSavedBudgets(token); // Fetch saved budgets
        setSavedBudgets(saved.saved_budgets); // Update state with saved budgets

        const viewers = await getViewerBudgets(token);
        const editors = await getEditorBudgets(token);
        setViewerBudgets(viewers.budgets);
        setEditorBudgets(editors.budgets);
      } catch (err: any) {
        setError(err.message || 'Failed to fetch budgets'); // Handle fetch error
      } finally {
        setLoading(false); // Loading finished
      }
    };

    fetchUserBudgets(); // Trigger fetch on mount
  }, [refreshFlag]); // Re-fetch budgets when refreshFlag changes

  // Function to handle creating a new budget
  const handleCreateNewBudget = async () => {
    // Sanitize input: trim whitespace, replace spaces with dashes, lowercase
    const sanitized = inputValue.trim().replace(/\s+/g, '-').toLowerCase();
    if (!sanitized) return; // Do nothing if input is empty after sanitizing

    // Check if budget with this name already exists to prevent duplicates
    if (budgets.find(b => b.name === sanitized)) {
      setError('A budget with this name already exists.');
      return;
    }

    try {
      const token = sessionStorage.getItem('token'); // Get token from sessionStorage
      if (!token) {
        setError('Authentication token is required.');
        return;
      }

      await createBudget(token, sanitized); // Call API to create new budget
      const { status } = await getBudgetStatus(token, sanitized); // Fetch new budget's status
      setBudgets([...budgets, { name: sanitized, status }]); // Add new budget to state list
      setInputValue(''); // Clear input field
      setError(null); // Clear any previous errors
      setShowInput(false); // Hide input form
    } catch (err: any) {
      setError(err.message || 'Failed to create budget'); // Show error if creation failed
    }
  };

  // Function to handle deleting a budget by name
  const handleDeleteBudget = async (budgetName: string) => {
    const confirmed = confirm(`Are you sure you want to delete "${budgetName}"?`); // Confirm with user
    if (confirmed) {
      try {
        const token = sessionStorage.getItem('token'); // Get token from sessionStorage
        if (!token) {
          setError('Authentication token is required.');
          return;
        }

        await deleteBudget(token, budgetName); // Call API to delete budget
        setBudgets(budgets.filter(budget => budget.name !== budgetName)); // Remove from state list
        setError(null); // Clear errors
      } catch (err: any) {
        setError(err.message || 'Failed to delete budget'); // Show error on failure
      }
    }
  };

  // Function to handle leaving viewer role for a specific budget
  const handleLeaveViewer = async (budgetName: string, ownerEmail: string) => {
  const token = sessionStorage.getItem('token'); // Get token from sessionStorage
  if (!token) return;

  try {
    await leaveAsViewer(token, budgetName, ownerEmail); // Call API to leave viewer role
    setViewerBudgets(viewerBudgets.filter(([name, email]) => !(name === budgetName && email === ownerEmail)));
    setRefreshFlag(prev => prev + 1);
  } catch (err) {
    alert("Failed to leave viewer role."); // Shoould never happen
    console.error(err);
  }
};

// Function to handle leaving editor role for a specific budget
const handleLeaveEditor = async (budgetName: string, ownerEmail: string) => {
  const token = sessionStorage.getItem('token'); // Get token from sessionStorage
  if (!token) return;

  try {
    await leaveAsEditor(token, budgetName, ownerEmail); // Call API to leave editor role
    setEditorBudgets(editorBudgets.filter(([name, email]) => !(name === budgetName && email === ownerEmail)));
    setRefreshFlag(prev => prev + 1);
  } catch (err) {
    alert("Failed to leave editor role."); // Should never happen
    console.error(err);
  }
};


  // Function to navigate to a specific budget page when clicked
  const goToBudget = (name: string) => {
    router.push(`/budgets/${name}`);
  };

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      {/* Navigation bar */}
      <Navbar />

      <div className="max-w-xl w-full mt-20 px-4">
        {/* Page title */}
        <h1 className="text-4xl font-bold text-center mb-6 text-gray-700">My Budgets</h1>

        <div className="bg-white shadow-md rounded-lg p-6">
          {/* Loading state message */}
          {loading ? (
            <p className="text-gray-500 text-center mb-4">Loading Budgets...</p>
          ) : budgets.length === 0 ? (
            // Show this message if user has no budgets
            <p className="text-gray-500 text-center mb-4">No budgets yet. Create one!</p>
          ) : (
            // List budgets if any exist
            <ul className="mb-4">
              {budgets.map((budget, index) => (
                <li
                  key={index}
                  className="flex justify-between items-center py-2 border-b border-gray-200"
                >
                  <div className="flex items-center">
                    {/* Budget name clickable to go to budget page */}
                    <span
                      className="text-blue-600 hover:underline cursor-pointer"
                      onClick={() => goToBudget(budget.name)}
                    >
                      {budget.name}
                    </span>
                    {/* Status badge: green for public, red for private */}
                    <span
                      className={`ml-2 text-xs px-2 py-0.5 rounded-full font-medium ${
                        budget.status === 'public'
                          ? 'bg-green-100 text-green-700'
                          : 'bg-red-100 text-red-700'
                      }`}
                    >
                      {budget.status}
                    </span>
                  </div>
                  {/* Delete button */}
                  <button
                    onClick={() => {
                      handleDeleteBudget(budget.name);
                      setError(null); // Clear errors on new delete attempt
                    }}
                    className="text-red-500 hover:text-red-700 ml-4"
                    title="Delete budget"
                  >
                    🗑️
                  </button>
                </li>
              ))}
            </ul>
          )}

          {/* Show error messages if any */}
          {error && (
            <p className="text-red-500 text-sm mb-2 text-center">{error}</p>
          )}

          {/* Conditionally show input form or button to create new budget */}
          {showInput ? (
            <div className="mb-4">
              {/* Input field for new budget name */}
              <input
                type="text"
                className="w-full border border-gray-300 text-gray-700 rounded px-3 py-2 mb-2"
                placeholder="Enter budget name"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
              />
              {/* Submit and Cancel buttons */}
              <div className="flex gap-2">
                <button
                  onClick={handleCreateNewBudget}
                  className="bg-green-500 text-white px-4 py-2 rounded hover:bg-green-600"
                >
                  Submit
                </button>
                <button
                  onClick={() => {
                    setShowInput(false);
                    setInputValue('');
                    setError(null);
                  }}
                  className="bg-gray-300 text-gray-800 px-4 py-2 rounded hover:bg-gray-400"
                >
                  Cancel
                </button>
              </div>
            </div>
          ) : (
            // Button to show input form
            <button
              onClick={() => setShowInput(true)}
              className="w-full bg-yellow-400 text-white py-2 px-4 rounded hover:bg-yellow-500"
            >
              Create New Budget
            </button>
          )}
        </div>

        {/* Section for saved budgets */}
        {savedBudgets.length > 0 && (
          <div className="mt-10 bg-white shadow-md rounded-lg p-6">
            <h2 className="text-2xl font-bold mb-4 text-gray-700">Saved Budgets</h2>
            <ul>
              {/* List saved budgets with options to copy or delete */}
              {savedBudgets.map((sb, i) => (
                <li key={i} className="flex justify-between items-center py-2 border-b border-gray-200">
                  <div>
                    <span className="text-blue-600 cursor-pointer hover:underline"
                      onClick={() => router.push(`/saved-budgets/${encodeURIComponent(sb.saved_name)}?original_budget=${encodeURIComponent(sb.original_budget_name)}&original_owner=${encodeURIComponent(sb.original_owner_email)}`)}
                    >
                      {sb.saved_name}
                    </span>
                    <span className="ml-2 text-xs text-gray-500">(Saved: {new Date(sb.saved_at).toLocaleString()})</span>
                  </div>
                  <div className="flex gap-2 items-center">
                    <button
                      onClick={() => {
                        setBudgetToCopy(sb); // Set the budget to copy
                        setShowSaveModal(true); // Show the save modal
                      }}
                      className="text-blue-500 hover:text-blue-700 text-sm border border-blue-500 px-2 py-0.5 rounded"
                      title="Copy to My Budgets"
                    >
                      Save
                    </button>
                    <button
                      onClick={async () => {
                        if (!confirm("Delete this saved budget?")) return;
                        try {
                          const token = sessionStorage.getItem('token');
                          if (!token) return;
                          await deleteSavedBudget(token, sb.original_budget_name, sb.original_owner_email); // Delete saved budget
                          setSavedBudgets(savedBudgets.filter(b =>
                            !(b.original_budget_name === sb.original_budget_name && b.original_owner_email === sb.original_owner_email) 
                          ));
                        } catch (err) {
                          alert("Failed to delete saved budget."); // Should never happen
                        }
                      }}
                      className="text-red-500 hover:text-red-700"
                      title="Delete saved budget"
                    >
                      🗑️
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Invitations section */}
        {(viewerBudgets.length > 0 || editorBudgets.length > 0) && (
          <div className="mt-10 bg-white shadow-md rounded-lg p-6">
            <h2 className="text-2xl font-bold mb-4 text-gray-700">Invitations</h2>

            {/* List of budgets where the user is a viewer */}
            {viewerBudgets.length > 0 && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-600 mb-2">Viewer Role:</h3>
                <ul>
                  {viewerBudgets.map(([email, name], i) => (
                    <li 
                      key={`viewer-${i}`} 
                      className="flex justify-between items-center py-1 border-b border-gray-200">
                      <div
                        className="text-blue-600 hover:underline cursor-pointer"
                        onClick={() => router.push(`/invited-budgets/${encodeURIComponent(name)}?owner=${encodeURIComponent(email)}&role=viewer`)}
                      >
                        <div>{name}</div>
                        <div className="text-xs text-gray-500">owner: {email}</div>
                      </div>
                      <button
                        onClick={() => handleLeaveViewer(name, email)} // Leave viewer button
                        className="text-red-500 hover:text-red-700 text-sm ml-4"
                      >
                        Leave
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* List of budgets where the user is an editor */}
            {editorBudgets.length > 0 && (
              <div>
                <h3 className="text-lg font-semibold text-gray-600 mb-2">Editor Role:</h3>
                <ul>
                  {editorBudgets.map(([email, name], i) => (
                    <li 
                      key={`editor-${i}`} 
                      className="flex justify-between items-center py-1 border-b border-gray-200">
                      <div
                        className="text-blue-600 hover:underline cursor-pointer"
                        onClick={() => router.push(`/invited-budgets/${encodeURIComponent(name)}?owner=${encodeURIComponent(email)}&role=editor`)}
                      >
                        <div>{name}</div>
                        <div className="text-xs text-gray-500">owner: {email}</div>
                      </div>
                      <button
                        onClick={() => handleLeaveEditor(name, email)} // Leave editor button
                        className="text-red-500 hover:text-red-700 text-sm ml-4"
                      >
                        Leave
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Modal for saving a budget */}
      {showSaveModal && (
        <div className="fixed inset-0 bg-opacity-30 flex items-center justify-center z-50">
          <div className="bg-white p-6 rounded shadow-lg max-w-sm w-full">
            <h2 className="text-lg text-gray-700 font-semibold mb-2">Save Budget As</h2>
            <input
              type="text"
              className="w-full border text-gray-700 border-gray-700 rounded px-3 py-2 mb-4"
              placeholder="Enter new budget name"
              value={newBudgetName}
              onChange={(e) => setNewBudgetName(e.target.value)} // Set new budget name on change
            />
            {modalError && (
              <p className="text-red-500 text-sm mt-[-0.5rem] mb-3">{modalError}</p>
            )}
            <div className="flex justify-end gap-2">
              <button
                onClick={() => {
                  setShowSaveModal(false); // Close modal
                  setNewBudgetName(''); // Clear input
                  setModalError(''); // Clear error
                }}
                className="px-4 py-2 text-gray-700 border border-gray-400 rounded hover:bg-gray-100"
              >
                Cancel
              </button>
              <button
                onClick={async () => {
                  const token = sessionStorage.getItem('token'); // Get token from sessionStorage
                  if (!token || !budgetToCopy || !newBudgetName.trim()) return;

                  try {
                    // Get the saved budget snapshot
                    const { snapshot } = await getSavedBudget(
                      token,
                      budgetToCopy.original_budget_name,
                      budgetToCopy.original_owner_email
                    );

                    await saveFromSnapshot(token, newBudgetName.trim(), snapshot); // Save the new budget
                    setRefreshFlag(prev => prev + 1); // Trigger refresh to update budgets
                    setShowSaveModal(false); // Close modal
                    setNewBudgetName(''); // Clear input
                    setBudgetToCopy(null); // Clear budget to copy
                    setModalError(''); // Clear error
                  } catch (err: any) {
                    setModalError(err.message || "Failed to save budget."); // Show error if saving fails
                  }

                }}
                className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
              >
                Save
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
