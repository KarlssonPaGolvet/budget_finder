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
}

// ExpenditureSection component
// This component allows the user to add, view, and delete expenditures.
const ExpenditureSection: React.FC<ExpenditureSectionProps> = ({
  elements,
  expenditure,
  setExpenditure,
  amount,
  setAmount,
  handleAddElement,
  elementError,
  handleDeleteElement,
}) => {
  return (
    <div className="mb-6">
      {/* Header for the expenditure section */}
      <h2 className="text-xl font-semibold mb-2">Add Expenditure</h2>

      {/* Input fields for adding a new expenditure */}
      <input
        type="text"
        placeholder="Expenditure"
        value={expenditure}
        onChange={(e) => {
          setExpenditure(e.target.value); // Set the state for the expenditure name
        }}
        className="border px-3 py-1 mr-2 rounded"
      />
      <input
        type="number"
        placeholder="Amount"
        value={amount}
        onChange={(e) => setAmount(e.target.value)} // Set the state for the expenditure amount
        className="border px-3 py-1 mr-2 rounded"
      />
      <button
        onClick={handleAddElement} // Function to handle adding a new expenditure
        className="bg-green-500 text-white px-4 py-1 rounded hover:bg-green-600"
      >
        Add
      </button>

      {elementError && <p className="text-red-500 text-xs mt-2">{elementError}</p>}

      {/* List of current expenditures */}
      {elements.length > 0 && (
        <div className="mt-6">
          <h2 className="text-lg font-semibold mb-2">Expenditures</h2>
          <ul>
            {elements.map((el, i) => (
              <li key={i} className="mb-2 flex justify-between items-center">
                <div>
                  <Link href={`/budgets/${el.path}`} className="text-blue-500 hover:underline">
                    {el.name} (${el.amount})
                  </Link>
                  <span
                    className={`ml-2 text-sm font-medium ${
                      el.status === 'public' ? 'text-green-600' : 'text-red-600'
                    }`}
                  >
                    [{el.status}]
                  </span>
                </div>
                <button
                  onClick={() => handleDeleteElement(el.path)} // Function to handle deleting an expenditure
                  className="text-red-500 hover:text-red-700 ml-2"
                >
                  🗑️
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

export default ExpenditureSection;
