import React from 'react';
import Link from 'next/link';

// Interface for the props
interface ExpenditureSectionProps {
  elements: { name: string; amount: number; path: string; status: 'public' | 'private' }[];
  expenditure: string;
  setExpenditure: (value: string) => void;
  amount: string;
  setAmount: (value: string) => void;
  handleAddElement: () => void;
  elementError: string;
  handleDeleteElement: (path: string) => void;
  query?: string | null;
  ownerEmail?: string | null;
  readonly?: boolean;
  basePath: 'budget-display' | 'saved-budgets' | 'invited-budgets';
  role?: 'viewer' | 'editor' | null;
}

// ExpenditureSection component
// This component allows the user to add, view, and delete expenditures.
/**
 * ExpenditureSection component displays a list of expenditures, allows adding new expenditures, and deleting existing ones.
 * @param elements - Array of expenditure elements to display
 * @param expenditure - Current expenditure input value
 * @param setExpenditure - Function to update the expenditure input value
 * @param amount - Current amount input value
 * @param setAmount - Function to update the amount input value
 * @param handleAddElement - Function to handle adding a new expenditure element
 * @param elementError - Error message for the expenditure input
 * @param handleDeleteElement - Function to handle deleting an expenditure element
 * @param query - Optional query string for filtering expenditures
 * @param ownerEmail - Optional email of the owner for filtering expenditures
 * @param readonly - Optional boolean to indicate if the section is read-only
 * @param basePath - Base path for the links to expenditures, either 'budget-display' or 'saved-budgets'
 * @param role - Optional role of the user, either 'viewer' or 'editor'
 */
const ExpenditureSection: React.FC<ExpenditureSectionProps> = ({
  elements,
  expenditure,
  setExpenditure,
  amount,
  setAmount,
  handleAddElement,
  elementError,
  handleDeleteElement,
  query,
  ownerEmail,
  readonly = false,
  basePath,
  role = null,
}) => {
  return (
    <div className="mb-6">

      {/* Input fields for adding a new expenditure */}
      {!readonly && (
        <>
          {/* Header for the expenditure section */}
          <h2 className="text-xl font-semibold mb-2">Add Expenditure</h2>
          <input
            type="text"
            placeholder="Expenditure"
            value={expenditure}
            onChange={(e) => setExpenditure(e.target.value)}
            className="border px-3 py-1 mr-2 rounded"
          />
          <input
            type="number"
            placeholder="Amount"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            className="border px-3 py-1 mr-2 rounded"
          />
          <button
            onClick={handleAddElement}
            className="bg-green-500 text-white px-4 py-1 rounded hover:bg-green-600"
          >
            Add
          </button>
          {elementError && <p className="text-red-500 text-xs mt-2">{elementError}</p>}
        </>
      )}

      {elementError && <p className="text-red-500 text-xs mt-2">{elementError}</p>}


      {/* Header for the list of expenditures */}
      <h2 className="text-xl font-semibold mt-6 mb-2">Expenditures</h2>

      {/* List of current expenditures */}
      {elements.length > 0 ? (
        <ul>
          {elements.map((el, i) => (
            <li key={i} className="mb-2 flex justify-between items-center">
              <div>
                {readonly ? (
                  role === 'viewer' || role === 'editor' ? (
                    <Link
                      href={`/invited-budgets/${el.path}?owner=${encodeURIComponent(ownerEmail || '')}&role=${role}`}
                      className="text-blue-600 hover:underline"
                    >
                      {el.name} (${el.amount.toFixed(2)})
                    </Link>
                  ) : el.status === 'public' ? (
                    <Link
                      href={`/${basePath}/${el.path}${
                        query ? `?q=${encodeURIComponent(query)}&` : '?'
                      }${
                        basePath === 'budget-display'
                          ? `owner_email=${encodeURIComponent(ownerEmail || '')}`
                          : `original_owner=${encodeURIComponent(ownerEmail || '')}`
                      }`}
                      className="text-blue-600 hover:underline"
                    >
                      {el.name} (${el.amount.toFixed(2)})
                    </Link>
                  ) : (
                    <span className="text-gray-600">
                      {el.name} (${el.amount.toFixed(2)})
                    </span>
                  )
                ) : (
                  <Link href={`/budgets/${el.path}`} className="text-blue-500 hover:underline">
                    {el.name} (${el.amount.toFixed(2)})
                  </Link>
                )}

                <span
                  className={`ml-2 text-sm font-medium ${
                    el.status === 'public' ? 'text-green-600' : 'text-red-600'
                  }`}
                >
                  [{el.status}]
                </span>
              </div>
              {!readonly && (
                <button
                  onClick={() => handleDeleteElement(el.path)}
                  className="text-red-500 hover:text-red-700 ml-2"
                >
                  🗑️
                </button>
              )}
            </li>
          ))}
        </ul>
      ) : (
        <p className="text-gray-500 text-s">No expenditures.</p>
      )}
    </div>
  );
};

export default ExpenditureSection;
