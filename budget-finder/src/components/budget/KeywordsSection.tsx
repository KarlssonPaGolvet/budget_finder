import React from 'react';

// Interface for the props
interface KeywordsSectionProps {
  keywords: string[];
  newKeywordsInput: string;
  setNewKeywordsInput: (value: string) => void;
  keywordError: string;
  handleReplaceKeywords: () => void;
  readonly?: boolean;
}

// KeywordsSection component
// This component allows the user to manage keywords associated with a budget.
const KeywordsSection: React.FC<KeywordsSectionProps> = ({
  keywords,
  newKeywordsInput,
  setNewKeywordsInput,
  keywordError,
  handleReplaceKeywords,
  readonly = false,
}) => {
  // Function to handle input change
  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const input = e.target.value;
    setNewKeywordsInput(input); // Update the state with the new input

    // Create an array of keywords from the input
    const keywordArray = input
      .split(',') // Split the input by commas
      .map(k => k.trim()) // Remove whitespace from each keyword
      .filter(k => k.length > 0); // Filter out empty keywords

    if (keywordArray.length > 10) {
      // Error should already be managed in parent with setKeywordError
    }
  };

  return readonly ? (
    <div className="mb-6">
      <h2 className="text-xl font-semibold mb-2">Keywords</h2>
      {keywords.length > 0 ? (
        <div className="flex flex-wrap gap-2">
          {keywords.map((k, i) => (
            <span key={i} className="px-3 py-1 bg-yellow-100 rounded-full text-sm">
              {k}
            </span>
          ))}
        </div>
      ) : (
        <p className="text-gray-500">No keywords.</p>
      )}
    </div>
  ) : (
    <div className="mb-6">
      <h2 className="text-xl font-semibold mb-2 flex items-center gap-2">
        Keywords
        <span className="relative">
          <span className="group w-5 h-5 flex items-center justify-center rounded-full bg-gray-300 text-xs font-bold text-gray-700 cursor-default">
            i
            <div className="absolute bottom-full mb-2 w-60 p-2 text-xs bg-white text-gray-700 border rounded shadow-lg opacity-0 group-hover:opacity-100 transition-opacity duration-200 z-10 pointer-events-none">
              When your budget is public, keywords help others discover it.
              You can add up to 10 keywords. Separate them with commas.
            </div>
          </span>
        </span>
      </h2>

      {keywords.length > 0 ? (
        <p className="mb-2">
          Current: <span className="text-gray-800">{keywords.join(', ')}</span>
        </p>
      ) : (
        <p className="mb-2 text-gray-500">No keywords set.</p>
      )}

      <input
        type="text"
        placeholder="Comma-separated (e.g. travel, food)"
        value={newKeywordsInput}
        onChange={(e) => setNewKeywordsInput(e.target.value)}
        className="border px-3 py-1 rounded w-full mb-1"
      />
      {keywordError && <p className="text-red-500 text-xs mb-2">{keywordError}</p>}
      <button
        onClick={handleReplaceKeywords}
        disabled={!!keywordError}
        className={`px-4 py-1 rounded text-white ${
          keywordError ? 'bg-purple-300 cursor-not-allowed' : 'bg-purple-500 hover:bg-purple-600'
        }`}
      >
        Replace Keywords
      </button>
    </div>
  );

};

export default KeywordsSection;
