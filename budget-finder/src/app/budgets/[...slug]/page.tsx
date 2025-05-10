'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import NavbarSignedIn from '@/components/NavbarSignedIn';
import {
  createBudgetElement,
  getBudgetElementsByParent,
  deleteBudgetElement,
  updateBudgetElementAmount,
  getBudgetElementAmount,
} from '@/utils/api';

export default function BudgetPage() {
  const { slug } = useParams();
  const router = useRouter();

  const [totalAmount, setTotalAmount] = useState<number>(0);
  const [elements, setElements] = useState<{ name: string; amount: number }[]>([]);
  const [category, setCategory] = useState('');
  const [amount, setAmount] = useState('');
  const [newTotal, setNewTotal] = useState('');

  const path = Array.isArray(slug) ? slug.join('/') : slug;
  const currentName = Array.isArray(slug) ? slug[slug.length - 1] : slug;
  const parentPath = Array.isArray(slug) && slug.length > 1 ? slug.slice(0, -1).join('/') : null;

  useEffect(() => {
    const fetchData = async () => {
      const token = localStorage.getItem('token');
      if (!token) return;

      try {
        // Get total amount for current budget element
        const { amount } = await getBudgetElementAmount(token, slug[0], currentName);
        setTotalAmount(amount);

        // Get children of current budget element
        const { elements } = await getBudgetElementsByParent(token, slug[0], currentName);
        setElements(elements.map(e => ({ name: e.name, amount: e.amount })));
      } catch (err) {
        console.error(err);
      }
    };

    fetchData();
  }, [slug]);

  const handleAddElement = async () => {
    const token = localStorage.getItem('token');
    if (!token) return;

    const trimmed = category.trim();
    const amt = parseFloat(amount);
    if (!trimmed || isNaN(amt)) return;

    try {
      await createBudgetElement(token, slug[0], trimmed, amt, currentName);
      setElements([...elements, { name: trimmed, amount: amt }]);
      setCategory('');
      setAmount('');
    } catch (err) {
      console.error(err);
    }
  };

  const handleTotalSubmit = async () => {
    const token = localStorage.getItem('token');
    if (!token) return;

    const parsed = parseFloat(newTotal);
    if (!isNaN(parsed)) {
      try {
        await updateBudgetElementAmount(token, slug[0], currentName, parsed);
        setTotalAmount(parsed);
        setNewTotal('');
      } catch (err) {
        console.error(err);
      }
    }
  };

  const handleDeleteElement = async (elementName: string) => {
    const token = localStorage.getItem('token');
    if (!token) return;

    try {
      await deleteBudgetElement(token, slug[0], elementName);
      setElements(elements.filter(el => el.name !== elementName));
    } catch (err) {
      console.error(err);
    }
  };

  const backPath = parentPath ? `/budgets/${parentPath}` : '/budgets';

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      <NavbarSignedIn />
      <div className="max-w-xl text-gray-700 w-full">
        <button onClick={() => router.push(backPath)} className="mb-4 mt-5 text-blue-600 hover:underline">⬅ Back</button>
        <h1 className="text-3xl font-bold mb-2">Budget: {currentName}</h1>
        <div className="mb-4">
          <label className="block mb-1 font-medium">Total Amount:</label>
          <div className="flex items-center gap-2">
            <input
              type="number"
              value={newTotal}
              placeholder={totalAmount.toString()}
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
              totalAmount - elements.reduce((sum, el) => sum + el.amount, 0) < 0
                ? 'text-red-500'
                : 'text-green-500'
            }`}
          >
            Remaining: ${(totalAmount - elements.reduce((sum, el) => sum + el.amount, 0)).toFixed(2)}
          </p>
        </div>
        <div className="mb-6">
          <h2 className="text-xl font-semibold mb-2">Add Category</h2>
          <input
            type="text"
            placeholder="Category"
            value={category}
            onChange={e => setCategory(e.target.value)}
            className="border px-3 py-1 mr-2 rounded"
          />
          <input
            type="number"
            placeholder="Amount"
            value={amount}
            onChange={e => setAmount(e.target.value)}
            className="border px-3 py-1 mr-2 rounded"
          />
          <button
            onClick={handleAddElement}
            className="bg-green-500 text-white px-4 py-1 rounded hover:bg-green-600"
          >
            Add
          </button>
        </div>

        {elements.length > 0 && (
          <div>
            <h2 className="text-lg font-semibold mb-2">Sub-Budgets</h2>
            <ul>
              {elements.map((el, i) => (
                <li key={i} className="mb-2 flex justify-between items-center">
                  <Link href={`/budgets/${path}/${el.name}`} className="text-blue-500 hover:underline">
                    {el.name} (${el.amount})
                  </Link>
                  <button
                    onClick={() => handleDeleteElement(el.name)}
                    className="text-red-500 hover:text-red-700 ml-2"
                  >
                    🗑️
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}
