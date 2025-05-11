'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import NavbarSignedIn from '@/components/NavbarSignedIn';
import { createBudget, getBudgets, deleteBudget } from '@/utils/api';

export default function BudgetsPage() {
    const [budgets, setBudgets] = useState<string[]>([]);
    const [error, setError] = useState<string | null>(null);
    const [showInput, setShowInput] = useState(false);
    const [inputValue, setInputValue] = useState('');
    const [loading, setLoading] = useState(true);
    const router = useRouter();

    useEffect(() => {
        const fetchUserBudgets = async () => {
            const token = localStorage.getItem('token');
            if (!token) {
                setError('Authentication token is required.');
                setLoading(false);
                return;
            }

            try {
                const { budgets: userBudgets } = await getBudgets(token);
                setBudgets(userBudgets);
            } catch (err: any) {
                setError(err.message || 'Failed to fetch budgets');
            } finally {
                setLoading(false);
            }
        };

        fetchUserBudgets();
    }, []);

    const createNewBudget = async () => {
        const sanitized = inputValue.trim().replace(/\s+/g, '-').toLowerCase();
        if (!sanitized) return;

        if (budgets.includes(sanitized)) {
            setError('A budget with this name already exists.');
            return;
        }

        try {
            const token = localStorage.getItem('token');
            if (!token) {
                setError('Authentication token is required.');
                return;
            }

            await createBudget(token, sanitized);
            setBudgets([...budgets, sanitized]);
            setInputValue('');
            setError(null);
            setShowInput(false);
        } catch (err: any) {
            setError(err.message || 'Failed to create budget');
        }
    };

    const deleteBudgetHandler = async (budgetName: string) => {
        const confirmed = confirm(`Are you sure you want to delete "${budgetName}"?`);
        if (confirmed) {
            try {
                const token = localStorage.getItem('token');
                if (!token) {
                    setError('Authentication token is required.');
                    return;
                }

                await deleteBudget(token, budgetName);
                setBudgets(budgets.filter(budget => budget !== budgetName));
                setError(null);
            } catch (err: any) {
                setError(err.message || 'Failed to delete budget');
            }
        }
    };

    const goToBudget = (name: string) => {
        router.push(`/budgets/${name}`);
    };

    return (
        <div className="min-h-screen flex flex-col items-center bg-gray-50">
            <NavbarSignedIn />

            <div className="max-w-xl w-full mt-20 px-4">
                <h1 className="text-4xl font-bold text-center mb-6 text-gray-700">My Budgets</h1>

                <div className="bg-white shadow-md rounded-lg p-6">
                    {loading ? (
                        <p className="text-gray-500 text-center mb-4">Loading Budgets...</p>
                    ) : budgets.length === 0 ? (
                        <p className="text-gray-500 text-center mb-4">No budgets yet. Create one!</p>
                    ) : (
                        <ul className="mb-4">
                            {budgets.map((budget, index) => (
                                <li
                                    key={index}
                                    className="flex justify-between items-center py-2 border-b border-gray-200"
                                >
                                    <span
                                        className="text-blue-600 hover:underline cursor-pointer"
                                        onClick={() => goToBudget(budget)}
                                    >
                                        {budget}
                                    </span>
                                    <button
                                        onClick={() => {
                                            deleteBudgetHandler(budget);
                                            setError(null);
                                        }}
                                        className="text-red-500 hover:text-red-700 ml-4"
                                        title="Delete budget"
                                    >
                                        🗑️
                                    </button>
                                </li>
                            ))}
                        </ul>
                    )}

                    {error && (
                        <p className="text-red-500 text-sm mb-2 text-center">{error}</p>
                    )}

                    {showInput ? (
                        <div className="mb-4">
                            <input
                                type="text"
                                className="w-full border border-gray-300 text-gray-700 rounded px-3 py-2 mb-2"
                                placeholder="Enter budget name"
                                value={inputValue}
                                onChange={(e) => setInputValue(e.target.value)}
                            />
                            <div className="flex gap-2">
                                <button
                                    onClick={createNewBudget}
                                    className="bg-green-500 text-white px-4 py-2 rounded hover:bg-green-600"
                                >
                                    Submit
                                </button>
                                <button
                                    onClick={() => {
                                        setShowInput(false);
                                        setInputValue('');
                                        setError(null);
                                    }}
                                    className="bg-gray-300 text-gray-800 px-4 py-2 rounded hover:bg-gray-400"
                                >
                                    Cancel
                                </button>
                            </div>
                        </div>
                    ) : (
                        <button
                            onClick={() => setShowInput(true)}
                            className="w-full bg-yellow-400 text-white py-2 px-4 rounded hover:bg-yellow-500"
                        >
                            Create New Budget
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
}
