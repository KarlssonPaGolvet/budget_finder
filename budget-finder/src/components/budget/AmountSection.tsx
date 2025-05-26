import React from 'react';

// Interface for the props
interface AmountSectionProps {
  Other: number;
  incomeSources: { source_name: string; amount: number }[];
  elements: { amount: number }[];
  newTotal: string;
  setNewTotal: (value: string) => void;
  handleTotalSubmit: () => void;
  readonly?: boolean;
  isRoot?: boolean;
}

/**
 * AmountSection component displays the budgeted amount, allows the user to update it, and shows the remaining balance.
 * @param Other - The initial budgeted amount
 * @param incomeSources - Array of income sources with their names and amounts
 * @param elements - Array of expenditure elements with their amounts
 * @param newTotal - The new total amount input by the user
 * @param setNewTotal - Function to update the new total amount
 * @param handleTotalSubmit - Function to handle the submission of the new total amount
 * @param readonly - Optional boolean to indicate if the section is read-only
 * @param isRoot - Optional boolean to indicate if this is the root section (used for different headings)
 */
const AmountSection: React.FC<AmountSectionProps> = ({
  Other,
  incomeSources,
  elements,
  newTotal,
  setNewTotal,
  handleTotalSubmit,
  readonly = false,
  isRoot = false,
}) => {
  const totalIncome = incomeSources.reduce((sum, src) => sum + src.amount, 0); // Calculate the total income from all sources
  const totalExpenditure = elements.reduce((sum, el) => sum + el.amount, 0); // Calculate the total expenditure from all elements 
  const remaining = Other + totalIncome - totalExpenditure; // Calculate the remaining balance

  return (
    <div className="mb-4">
      {/* Budgeted amount section */}
      {readonly ? (
        <h2 className="text-xl font-semibold mb-2">
          {isRoot ? 'Money from Previously' : 'Budgeted Amount'}
        </h2>
      ) : (
        <label className="block mb-1 font-medium">
          {isRoot ? 'Money from previously:' : 'Budgeted amount:'}
        </label>
      )}
      {!readonly ? (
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
      ) : (
        <p className="text-gray-700 text-lg font-medium">${Other.toFixed(2)}</p>
      )}

      {/* Remaining balance section */}
      {readonly ? (
        <div className="mb-6 mt-2">
          <h2 className="text-xl font-semibold mb-2">Remaining Amount</h2>
          <p className={remaining < 0 ? 'text-red-600 font-bold' : 'text-green-600 font-bold'}>
            ${remaining.toFixed(2)}
          </p>
        </div>
      ) : (
        <p
          className={`text-sm mt-1 ${
            remaining < 0 ? 'text-red-500' : 'text-green-500'
          }`}
        >
          Remaining: ${remaining.toFixed(2)}
        </p>
      )}
    </div>
  );
};

export default AmountSection;
