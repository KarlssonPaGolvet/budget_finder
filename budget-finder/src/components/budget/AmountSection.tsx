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

// AmountSection component
// This component displays the budgeted amount, allows the user to update it, and shows the remaining balance.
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

  // Calculate the total income from all sources
  const totalIncome = incomeSources.reduce((sum, src) => sum + src.amount, 0);
  // Calculate the total expenditure from all elements
  const totalExpenditure = elements.reduce((sum, el) => sum + el.amount, 0);
  // Calculate the remaining balance
  const remaining = Other + totalIncome - totalExpenditure;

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
