import React from 'react';

interface AmountSectionProps {
  Other: number;
  incomeSources: { source_name: string; amount: number }[];
  elements: { amount: number }[];
  newTotal: string;
  setNewTotal: (value: string) => void;
  handleTotalSubmit: () => void;
}

const AmountSection: React.FC<AmountSectionProps> = ({
  Other,
  incomeSources,
  elements,
  newTotal,
  setNewTotal,
  handleTotalSubmit,
}) => {
  const totalIncome = incomeSources.reduce((sum, src) => sum + src.amount, 0);
  const totalExpenditure = elements.reduce((sum, el) => sum + el.amount, 0);
  const remaining = Other + totalIncome - totalExpenditure;

  return (
    <div className="mb-4">
      <label className="block mb-1 font-medium">Budgeted amount:</label>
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

      <p
        className={`text-sm mt-1 ${
          remaining < 0 ? 'text-red-500' : 'text-green-500'
        }`}
      >
        Remaining: ${remaining.toFixed(2)}
      </p>
    </div>
  );
};

export default AmountSection;
