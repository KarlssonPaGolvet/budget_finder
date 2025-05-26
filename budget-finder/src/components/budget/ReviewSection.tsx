import React, { useRef, useEffect } from 'react';

// Interface definitions for a review
interface Review {
  reviewer: string;
  rating: number;
  text: string;
  timestamp: string;
}

// Interface for the user's review
interface MyReview {
  reviewer_email: string;
  rating: number;
  text: string;
  timestamp: string;
}

// Props for the ReviewSection component
interface ReviewSectionProps {
  isSignedIn: boolean;
  isOwner: boolean;
  reviews: Review[];
  myReview: MyReview | null;
  newRating: number;
  setNewRating: (value: number) => void;
  newText: string;
  setNewText: (value: string) => void;
  textareaRef: React.RefObject<HTMLTextAreaElement>;
  handleReviewSubmit: () => void;
  handleDeleteReview: () => void;
  deletingReview: boolean;
  averageRating: number;
}

/**
 * ReviewSection component displays user reviews for a budget item.
 * It allows signed-in users to submit their own reviews, view existing reviews, and delete their reviews if they are the owner.
 * @param isSignedIn - Indicates if the user is signed in
 * @param isOwner - Indicates if the user is the owner of the budget item
 * @param reviews - Array of existing reviews
 * @param myReview - The user's own review, if it exists
 * @param newRating - The rating value for the new review
 * @param setNewRating - Function to update the new rating value
 * @param newText - The text content for the new review
 * @param setNewText - Function to update the new review text
 * @param textareaRef - Reference to the textarea element for auto-resizing
 * @param handleReviewSubmit - Function to handle submitting a new review
 * @param handleDeleteReview - Function to handle deleting the user's review
 * @param deletingReview - Indicates if a review is currently being deleted
 * @param averageRating - The average rating calculated from all reviews
 */
export default function ReviewSection({
  isSignedIn,
  isOwner,
  reviews,
  myReview,
  newRating,
  setNewRating,
  newText,
  setNewText,
  textareaRef,
  handleReviewSubmit,
  handleDeleteReview,
  deletingReview,
  averageRating,
}: ReviewSectionProps) {
  // Effect to auto-resize the textarea based on content
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  }, [newText]); // Re-run when newText changes to adjust textarea height

  return (
    <div className="mb-10">
      <h2 className="text-xl font-semibold mb-2">Reviews</h2>
      {/* Display average rating if available */}
      <p className="mb-2 text-sm text-gray-600">
        Average rating: {averageRating.toFixed(1)} / 5
      </p>

      {/* Display the user review if it exists, the user not signed in and is not the owner */}
      {isSignedIn && !isOwner && (
        <div className="mb-4">
          {myReview && (
            <div className="relative border border-gray-300 rounded p-4 mb-4 bg-white">
              <h3 className="text-md font-semibold mb-1">Your Previous Review</h3>
              <p className="text-sm text-gray-600 mb-1">Rating: {myReview.rating} / 5</p>
              <p className="text-sm text-gray-700 whitespace-pre-wrap mb-2">{myReview.text}</p>
              <span className="absolute top-2 right-2 text-xs text-gray-500">
                {new Date(myReview.timestamp).toLocaleString()}
              </span>
              <button
                onClick={handleDeleteReview}
                disabled={deletingReview}
                className="absolute bottom-2 right-2 text-lg hover:text-red-600 cursor-pointer disabled:opacity-50"
                title="Delete review"
              >
                🗑️
              </button>
            </div>
          )}

          {/* Input fields for submitting a new review */}
          <label className="block mb-1">Your rating:</label>
          <select
            className="border px-2 py-1 mb-2"
            value={newRating}
            onChange={(e) => setNewRating(Number(e.target.value))}
          >
            {[1, 2, 3, 4, 5].map((r) => (
              <option key={r} value={r}>{r}</option>
            ))}
          </select>

          <label className="block mb-1">Your review (max 1000 characters):</label>
          <textarea
            ref={textareaRef}
            value={newText}
            onChange={(e) => setNewText(e.target.value)} // Function to update the new review text
            className="w-full border px-2 py-1 overflow-hidden resize-none"
            style={{ minHeight: '4rem' }}
          />
          <div className="flex justify-between items-center mt-2">
            <button
              onClick={handleReviewSubmit} // Function to handle submitting the new review
              className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
            >
              POST
            </button>
            <span
              className={`text-sm ${newText.length > 1000 ? 'text-red-500' : 'text-gray-500'}`}
            >
              {newText.length}/1000
            </span>
          </div>
        </div>
      )}

      {/* Display all user reviews */}
      <h2 className="text-lg font-semibold mb-2"> All user reviews: </h2>
      {reviews.length > 0 ? (
        reviews.map((review, i) => (
          <div key={i} className="mb-4 border rounded p-3 bg-white relative">
            <span className="absolute top-2 right-2 text-xs text-gray-500">
              {new Date(review.timestamp).toLocaleString()}
            </span>
            <p className="text-sm text-gray-800 mb-1 font-semibold">
              {review.reviewer} ({review.rating}/5)
            </p>
            <textarea
              readOnly
              value={review.text}
              className="w-full border rounded px-2 py-1 text-sm bg-gray-100 resize-none overflow-hidden"
              rows={1}
              ref={(el) => {
                if (el) {
                  el.style.height = 'auto';
                  el.style.height = `${el.scrollHeight}px`;
                }
              }}
            />
          </div>
        ))
      ) : (
        <p className="text-gray-500">No reviews yet.</p>
      )}
    </div>
  );
}