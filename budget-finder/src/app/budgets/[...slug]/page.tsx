'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import NavbarSignedIn from '@/components/NavbarSignedIn';

export default function BudgetPage() {
  const { slug } = useParams();
  const router = useRouter();

  const [totalAmount, setTotalAmount] = useState<number>(0);
  const [elements, setElements] = useState<{ category: string; amount: number }[]>([]);
  const [category, setCategory] = useState('');
  const [amount, setAmount] = useState('');
  const [isEditingTotal, setIsEditingTotal] = useState(false);
  const [newTotal, setNewTotal] = useState('');

  const path = Array.isArray(slug) ? slug.join('/') : slug;
  const currentName = Array.isArray(slug) ? slug[slug.length - 1] : slug;
  const localStorageKey = `budget-${path}`;
  const parentPath = Array.isArray(slug) && slug.length > 1 ? slug.slice(0, -1).join('/') : null;
  const parentKey = parentPath ? `budget-${parentPath}` : null;

  useEffect(() => {
    const stored = localStorage.getItem(localStorageKey);
    if (stored) {
      const parsed = JSON.parse(stored);
      setTotalAmount(parsed.totalAmount || 0);
      setElements(parsed.elements || []);
    } else if (parentKey) {
      const parent = localStorage.getItem(parentKey);
      if (parent) {
        const parsedParent = JSON.parse(parent);
        const inherited = parsedParent.elements.find((e: any) => e.category === currentName);
        if (inherited) {
          const inheritedAmount = inherited.amount;
  
          // Save this inherited value into this budget's storage
          const payload = JSON.stringify({ totalAmount: inheritedAmount, elements: [] });
          localStorage.setItem(localStorageKey, payload);
  
          setTotalAmount(inheritedAmount);
          setElements([]);
        }
      }
    }
  }, [slug]);
  

  const saveToStorage = (
    newElements: typeof elements,
    newTotal: number,
    propagateToParent = true
  ) => {
    const payload = JSON.stringify({ totalAmount: newTotal, elements: newElements });
    localStorage.setItem(localStorageKey, payload);

    // Propagate change to parent if needed
    if (propagateToParent && parentKey) {
      const parentRaw = localStorage.getItem(parentKey);
      if (parentRaw) {
        const parent = JSON.parse(parentRaw);
        const updatedParentElements = (parent.elements || []).map((el: any) =>
          el.category === currentName ? { ...el, amount: newTotal } : el
        );
        const updatedParent = {
          ...parent,
          elements: updatedParentElements,
        };
        localStorage.setItem(parentKey, JSON.stringify(updatedParent));
      }
    }
  };

  const addElement = () => {
    const trimmed = category.trim();
    const amt = parseFloat(amount);
    if (!trimmed || isNaN(amt)) return;

    const updated = [...elements, { category: trimmed, amount: amt }];
    setElements(updated);
    setCategory('');
    setAmount('');
    saveToStorage(updated, totalAmount);
  };

  const handleTotalSubmit = () => {
    const parsed = parseFloat(newTotal);
    if (!isNaN(parsed)) {
      setTotalAmount(parsed);
      saveToStorage(elements, parsed);
      setIsEditingTotal(false);
    }
  };

  const backPath = parentPath ? `/budgets/${parentPath}` : '/budgets';

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      <NavbarSignedIn />
      <div className="max-w-xl text-gray-700 w-full">
        <button onClick={() => router.push(backPath)} className="mb-4 text-blue-600 hover:underline">⬅ Back</button>
        <h1 className="text-3xl font-bold mb-2">Budget: {currentName}</h1>
  
        <div className="mb-4">
          <label className="block mb-1 font-medium">Total Amount:</label>
          <input
            type="number"
            value={totalAmount}
            onChange={(e) => {
              const newTotal = parseFloat(e.target.value);
              if (isNaN(newTotal)) return;
            
              setTotalAmount(newTotal);
              saveToStorage(elements, newTotal);
            
              // Update parent layer
              if (parentKey && currentName) {
                const parentRaw = localStorage.getItem(parentKey);
                if (parentRaw) {
                  const parsedParent = JSON.parse(parentRaw);
                  const updatedParentElements = parsedParent.elements.map((el: any) =>
                    el.category === currentName ? { ...el, amount: newTotal } : el
                  );
                  const updatedParent = {
                    totalAmount: parsedParent.totalAmount,
                    elements: updatedParentElements,
                  };
                  localStorage.setItem(parentKey, JSON.stringify(updatedParent));
                }
              }
            }}
            
            className="border px-3 py-1 rounded w-full"
          />
          <p className="text-sm text-gray-500 mt-1">
            Remaining: ${(totalAmount - elements.reduce((sum, el) => sum + el.amount, 0)).toFixed(2)}
          </p>
        </div>
  
        <div className="mb-6">
          <h2 className="text-xl font-semibold mb-2">Add Budget Element</h2>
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
            onClick={addElement}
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
                <li key={i} className="mb-2">
                  <Link href={`/budgets/${path}/${el.category}`} className="text-blue-500 hover:underline">
                    {el.category} (${el.amount})
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
  
}
