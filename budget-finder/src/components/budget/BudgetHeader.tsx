import React from 'react';

// Interface for the props
interface BudgetHeaderProps {
  currentName: string;
  lastUpdated: string | null;
  elementStatus: 'public' | 'private';
  handleToggleStatus: () => void;
  readonly?: boolean;
  statusError?: string | null;
}

/**
 * BudgetHeader component displays the budget title, last updated timestamp, and a button to toggle the visibility status of the budget.
 * @param currentName - The name of the current budget
 * @param lastUpdated - The timestamp of the last update, null if not available
 * @param elementStatus - The current visibility status of the budget, either 'public' or 'private'
 * @param handleToggleStatus - Function to handle toggling the visibility status
 * @param readonly - Optional boolean to indicate if the header is in read-only mode 
 */
const BudgetHeader: React.FC<BudgetHeaderProps> = ({
  currentName,
  lastUpdated,
  elementStatus,
  handleToggleStatus,
  readonly = false,
  statusError = null
}) => {
  return (
    <>
      {/* Budget title and last updated timestamp */}
      <div className="flex justify-between items-end mb-2">
        <h1 className="text-3xl font-bold">Budget: {currentName}</h1>
        {lastUpdated && (
          <span className="text-sm text-gray-500 ml-4 whitespace-nowrap">
            Last updated: {new Date(lastUpdated).toLocaleString()} 
          </span>
        )}
      </div>

      {/* Toggle visibility button */}
      {!readonly && (
        <div className="mb-4">
          <button
            onClick={handleToggleStatus} // Button to toggle the visibility status
            className={`w-24 px-4 py-1 rounded text-white font-semibold transition-colors duration-200 ${
              elementStatus === 'public' ? 'bg-green-500 hover:bg-green-600' : 'bg-red-500 hover:bg-red-600'
            }`}
          >
            {elementStatus}
          </button>
          {statusError && <p className="text-red-500 text-xs mt-2">{statusError}</p>} {/* Display any error messages */}
        </div>
      )}
    </>
  );
};

export default BudgetHeader;
