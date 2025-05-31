# Project Handin (Screencasts)

**- Project Screencast:** https://www.youtube.com/watch?v=rfo3o-mAvp8

**- Code Screencast:** https://www.youtube.com/watch?v=I45HyD8o6ds&t=35s

# Start the program:

Frontend: (Run from budget-finder folder)
npm run dev

Backend: (Run from backend folder)
python app.py

# TDDD27 - Project Specification

Budget Finder: A website where you can find and create budgets.

## Project Overview

Budget Finder offers functionality both to create and find budgets for a user. After creating a budget, the user can choose to keep it private, or post it. Posted budgets can be found and reviewed by users of the website, and a user can create multiple budgets, and choose for each one whether it is private or public.

## Functional Specification:

What functionality the system shall have.

- Creating budgets and an optional description.
- Posting budgets, and adding up to 10 keywords to be used for searching. 
- Searching for budgets.
- Sorting search results based on different requirements.
- Reviewing budgets with a star rating and optional comments.
- Everything is real-time, reviews are updated instantly to all users of the system and so are new posted budgets.

## Technical Specification:

### Frontend:

- Next.js will be used
- Node.js
- Validate basic input already in the frontend

### Backend:

- SQLite
- Python
- Flask
- HTTP request will be used for communication between frontend and backend
- SQL database
- Validate more input in the backend
