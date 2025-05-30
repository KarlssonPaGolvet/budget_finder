import { request } from './main';

/** Adds a review to a public budget */
export const addReview = (
  token: string,
  budget_name: string,
  owner_email: string,
  rating: number,
  text: string
) =>
  request<{ message: string }>('/add_review', 'POST', token, {
    budget_name,
    owner_email,
    rating,
    text,
  });

/** Deletes a review from a public budget */
export const deleteReview = (
  token: string,
  budget_name: string,
  owner_email: string
) =>
  request<{ message: string }>('/delete_review', 'DELETE', token, {
    budget_name,
    owner_email,
  });

/** Retrieves all reviews for a public budget */
export const getReviews = (
  budget_name: string,
  owner_email: string
) => {
  const query = new URLSearchParams({
    budget_name,
    owner_email,
  }).toString();

  return request<{ message: string; reviews: {
    reviewer_email: string;
    timestamp: string;
    rating: number;
    text: string;
  }[] }>(`/get_reviews?${query}`, 'GET');
};

/** Retrieves the current user's review for a public budget */
export const getMyReview = (
  token: string | null,
  budget_name: string,
  owner_email: string
) => {
  const query = new URLSearchParams({
    budget_name,
    owner_email,
  }).toString();

  return request<{ message: string; review: {
    reviewer: string;
    timestamp: string;
    rating: number;
    text: string;
  } }>(`/get_review?${query}`, 'GET', token);
};

/** Retrieves the average rating of a public budget */
export const getAverageRating = (
  budget_name: string,
  owner_email: string
) => {
  const query = new URLSearchParams({ budget_name, owner_email }).toString();
  return request<{ average_rating: number }>(`/get_average_rating?${query}`, 'GET');
};