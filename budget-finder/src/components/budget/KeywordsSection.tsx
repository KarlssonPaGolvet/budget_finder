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
/**
 * KeywordsSection component displays the current keywords, allows adding new keywords, and handles keyword errors.
 * @param keywords - Array of current keywords
 * @param newKeywordsInput - Input value for new keywords
 * @param setNewKeywordsInput - Function to update the new keywords input value
 * @param keywordError - Error message for the keywords input
 * @param handleReplaceKeywords - Function to handle replacing the current keywords with the new input
 * @param readonly - Optional boolean to indicate if the section is read-only
 */
const KeywordsSection: React.FC<KeywordsSectionProps> = ({
  keywords,
  newKeywordsInput,
  setNewKeywordsInput,
  keywordError,
  handleReplaceKeywords,
  readonly = false,
}) => {
  // Render the keywords section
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
    // Editable section for keywords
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
      {/* Display current keywords or a message if none are set */}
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
        onChange={(e) => setNewKeywordsInput(e.target.value)} // Function to update the new keywords input value
        className="border px-3 py-1 rounded w-full mb-1"
      />
      {keywordError && <p className="text-red-500 text-xs mb-2">{keywordError}</p>}
      <button
        onClick={handleReplaceKeywords} // Function to handle replacing keywords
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
