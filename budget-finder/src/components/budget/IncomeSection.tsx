import React from 'react';

// Interface for an income source
interface IncomeSource {
  source_name: string;
  amount: number;
}

// Interface for the props
interface IncomeSectionProps {
  incomeSources: IncomeSource[];
  incomeName: string;
  setIncomeName: (value: string) => void;
  incomeAmount: string;
  setIncomeAmount: (value: string) => void;
  handleAddIncomeSource: () => void;
  handleDeleteIncomeSource: (name: string) => void;
  readonly?: boolean;
}

/**
 * IncomeSection component displays a list of income sources, allows adding new income sources, and deleting existing ones.
 * @param incomeSources - Array of income sources to display
 * @param incomeName - Current income source name input value
 * @param setIncomeName - Function to update the income source name input value
 * @param incomeAmount - Current income source amount input value
 * @param setIncomeAmount - Function to update the income source amount input value
 * @param handleAddIncomeSource - Function to handle adding a new income source
 * @param handleDeleteIncomeSource - Function to handle deleting an income source
 * @param readonly - Optional boolean to indicate if the section is read-only
 */
const IncomeSection: React.FC<IncomeSectionProps> = ({
  incomeSources,
  incomeName,
  setIncomeName,
  incomeAmount,
  setIncomeAmount,
  handleAddIncomeSource,
  handleDeleteIncomeSource,
  readonly = false,
}) => {
  return (
    <div className="mb-6">
      {/* Header for the income section */}
      <h2 className="text-xl font-semibold mb-2">Income Sources</h2>

      {/* Input fields for adding a new income source */}
      {!readonly && (
        <>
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
        </>
      )}

      {/* List of current income sources */}
      <ul className="mt-3">
        {incomeSources.length > 0 ? (
          incomeSources.map((src, i) => (
            <li key={i} className="flex justify-between items-center">
              <span>
                {src.source_name}: ${src.amount}
              </span>
              {!readonly && (
                <button
                  onClick={() => handleDeleteIncomeSource(src.source_name)} // Function to handle deleting an income source
                  className="text-red-500 hover:text-red-700"
                >
                  🗑️
                </button>
              )}
            </li>
          ))
        ) : (
          <p className="text-gray-500">No income sources.</p>
        )}
      </ul>
    </div>
  );
};

export default IncomeSection;
