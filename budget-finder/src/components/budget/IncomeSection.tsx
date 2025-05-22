import React from 'react';

interface IncomeSource {
  source_name: string;
  amount: number;
}

interface IncomeSectionProps {
  incomeSources: IncomeSource[];
  incomeName: string;
  setIncomeName: (value: string) => void;
  incomeAmount: string;
  setIncomeAmount: (value: string) => void;
  handleAddIncomeSource: () => void;
  handleDeleteIncomeSource: (name: string) => void;
}

const IncomeSection: React.FC<IncomeSectionProps> = ({
  incomeSources,
  incomeName,
  setIncomeName,
  incomeAmount,
  setIncomeAmount,
  handleAddIncomeSource,
  handleDeleteIncomeSource,
}) => {
  return (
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

      <ul className="mt-3">
        {incomeSources.map((src, i) => (
          <li key={i} className="flex justify-between items-center">
            <span>
              {src.source_name}: ${src.amount}
            </span>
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
  );
};

export default IncomeSection;
