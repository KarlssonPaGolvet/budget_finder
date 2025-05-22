'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import NavbarSignedIn from '@/components/NavbarSignedIn';
import Link from 'next/link';
import BudgetHeader from '@/components/budget/BudgetHeader';
import AmountSection from '@/components/budget/AmountSection';
import ExpenditureSection from '@/components/budget/ExpenditureSection';
import IncomeSection from '@/components/budget/IncomeSection';
import KeywordsSection from '@/components/budget/KeywordsSection';
import {
  getUserData,
  createBudgetElement,
  getBudgetElementsByParent,
  deleteBudgetElement,
  updateBudgetElementAmount,
  getBudgetElementAmount,
  getKeywords,
  replaceKeywords,
  getBudgetStatus,
  updateBudgetStatus,
  getBudgetElementStatus,
  updateBudgetElementStatus,
  addIncomeSource,
  getIncomeSources,
  deleteIncomeSource,
  updateLastUpdated,
  getLastUpdated,
} from '@/utils/api';
import { socket } from '@/utils/socket';

export default function BudgetPage() {
  const { slug } = useParams();
  const router = useRouter();
  const path = Array.isArray(slug) ? slug.join('/') : slug;
  const currentName = Array.isArray(slug) ? slug[slug.length - 1] : slug;
  const parentPath = Array.isArray(slug) && slug.length > 1 ? slug.slice(0, -1).join('/') : null;

  const [Other, setOther] = useState<number>(0);
  const [elements, setElements] = useState<any[]>([]);
  const [expenditure, setExpenditure] = useState('');
  const [amount, setAmount] = useState('');
  const [newTotal, setNewTotal] = useState('');
  const [keywords, setKeywords] = useState<string[]>([]);
  const [newKeywordsInput, setNewKeywordsInput] = useState('');
  const [keywordError, setKeywordError] = useState('');
  const [budgetStatus, setBudgetStatus] = useState<'public' | 'private'>('private');
  const [elementStatus, setElementStatus] = useState<'public' | 'private'>('private');
  const [elementError, setElementError] = useState('');
  const [loading, setLoading] = useState(true);
  const [incomeSources, setIncomeSources] = useState<{ source_name: string; amount: number }[]>([]);
  const [incomeName, setIncomeName] = useState('');
  const [incomeAmount, setIncomeAmount] = useState('');
  const [ownerEmail, setOwnerEmail] = useState('');
  const [lastUpdated, setLastUpdated] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      const token = sessionStorage.getItem('token');
      if (!token || !slug || !slug[0]) return;

      try {
        const { email } = await getUserData(token);
        setOwnerEmail(email);

        const { last_updated } = await getLastUpdated(token, slug[0], email);
        setLastUpdated(last_updated);

        const { amount } = await getBudgetElementAmount(token, slug[0], path, email);
        setOther(amount);

        const { elements } = await getBudgetElementsByParent(token, slug[0], path, email);
        setElements(elements);

        const { keywords } = await getKeywords(token, slug[0], email);
        setKeywords(keywords);

        const { status: budgetStatus } = await getBudgetStatus(token, slug[0]);
        setBudgetStatus(budgetStatus);

        const { status: elementStatus } = await getBudgetElementStatus(token, slug[0], path);
        setElementStatus(elementStatus);

        await fetchIncomeSources(token, email);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [slug]);

  const updateTimestamp = async (token: string, budgetName: string) => {
    try {
      await updateLastUpdated(token, budgetName);
    } catch (err) {
      console.error('Failed to update timestamp:', err);
    }
  };

  const fetchIncomeSources = async (token: string, email: string) => {
    try {
      const { income_sources } = await getIncomeSources(token, slug[0], path, email);
      setIncomeSources(income_sources);
    } catch (err) {
      console.error(err);
    }
  };

  const sanitizeName = (name: string) =>
    name.trim().replace(/\s+/g, '-').replace(/[^a-zA-Z0-9\-]/g, '');

  const handleAddElement = async () => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    const trimmed = sanitizeName(expenditure);
    const amt = parseFloat(amount);
    if (!trimmed || isNaN(amt)) return;

    if (elements.some(el => el.name.toLowerCase() === trimmed.toLowerCase())) {
      setElementError('An expenditure with this name already exists.');
      return;
    }

    const childPath = path === slug[0] ? `${slug[0]}/${trimmed}` : `${path}/${trimmed}`;

    try {
      await createBudgetElement(token, slug[0], trimmed, amt, childPath, path);
      await updateTimestamp(token, slug[0]);
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
      setLastUpdated(last_updated);

      const { elements: updatedElements } = await getBudgetElementsByParent(token, slug[0], path, ownerEmail);
      setElements(updatedElements);
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });

      setExpenditure('');
      setAmount('');
      setElementError('');
    } catch (err) {
      console.error(err);
      setElementError('Failed to add expenditure. Try again.');
    }
  };

  const handleTotalSubmit = async () => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    const parsed = parseFloat(newTotal);
    if (!isNaN(parsed)) {
      try {
        await updateBudgetElementAmount(token, slug[0], path, parsed);
        await updateTimestamp(token, slug[0]);
        const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
        setLastUpdated(last_updated);
        setOther(parsed);
        setNewTotal('');
        socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
      } catch (err) {
        console.error(err);
      }
    }
  };

  const handleDeleteElement = async (childPath: string) => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    try {
      await deleteBudgetElement(token, slug[0], childPath);
      await updateTimestamp(token, slug[0]);
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
      setLastUpdated(last_updated);
      setElements(elements.filter(el => el.path !== childPath));
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
    }
  };

  const handleReplaceKeywords = async () => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    const keywordArray = newKeywordsInput
      .split(',')
      .map(k => k.trim())
      .filter(k => k.length > 0);

    if (keywordArray.length > 10) {
      setKeywordError('You can only have up to 10 keywords.');
      return;
    }

    try {
      await replaceKeywords(token, slug[0], keywordArray);
      await updateTimestamp(token, slug[0]);
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
      setLastUpdated(last_updated);
      setKeywords(keywordArray);
      setNewKeywordsInput('');
      setKeywordError('');
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
      alert('Failed to update keywords.');
    }
  };

  const handleToggleStatus = async () => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    const newStatus = elementStatus === 'private' ? 'public' : 'private';

    try {
      await updateBudgetElementStatus(token, slug[0], path, newStatus);
      setElementStatus(newStatus);

      if (slug[0] === currentName) {
        await updateBudgetStatus(token, slug[0], newStatus);
        setBudgetStatus(newStatus);
      }

      const { elements: updatedElements } = await getBudgetElementsByParent(token, slug[0], path, ownerEmail);
      setElements(updatedElements);
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
      alert('Failed to update status.');
    }
  };

  const handleAddIncomeSource = async () => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    const trimmed = incomeName.trim();
    const amt = parseFloat(incomeAmount);
    if (!trimmed || isNaN(amt)) return;

    try {
      await addIncomeSource(token, slug[0], path, trimmed, amt);
      await updateTimestamp(token, slug[0]);
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
      setLastUpdated(last_updated);
      await fetchIncomeSources(token, ownerEmail);
      setIncomeName('');
      setIncomeAmount('');
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
    }
  };

  const handleDeleteIncomeSource = async (name: string) => {
    const token = sessionStorage.getItem('token');
    if (!token) return;

    try {
      await deleteIncomeSource(token, slug[0], path, name);
      await updateTimestamp(token, slug[0]);
      const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
      setLastUpdated(last_updated);
      await fetchIncomeSources(token, ownerEmail);
      socket.emit('budget_updated', { budget_name: slug[0], owner_email: ownerEmail });
    } catch (err) {
      console.error(err);
    }
  };

  const backPath = parentPath ? `/budgets/${parentPath}` : '/budgets';

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      <NavbarSignedIn />

      {loading ? (
        <div className="flex-1 flex items-center justify-center text-gray-600 mt-20">
          Loading budget...
        </div>
      ) : (
        <div className="max-w-xl text-gray-700 w-full">
          <button onClick={() => router.push(backPath)} className="mb-4 mt-5 text-blue-600 hover:underline">
            ⬅ Back
          </button>

          {slug[0] !== currentName && (
            <button
              onClick={() => router.push(`/budgets/${slug[0]}`)}
              className="mb-4 ml-4 text-blue-600 hover:underline"
            >
              ⬆ Back to top
            </button>
          )}

          <BudgetHeader
            currentName={currentName}
            lastUpdated={lastUpdated}
            elementStatus={elementStatus}
            handleToggleStatus={handleToggleStatus}
          />

          <AmountSection
            Other={Other}
            incomeSources={incomeSources}
            elements={elements}
            newTotal={newTotal}
            setNewTotal={setNewTotal}
            handleTotalSubmit={handleTotalSubmit}
          />

          <IncomeSection
            incomeSources={incomeSources}
            incomeName={incomeName}
            setIncomeName={setIncomeName}
            incomeAmount={incomeAmount}
            setIncomeAmount={setIncomeAmount}
            handleAddIncomeSource={handleAddIncomeSource}
            handleDeleteIncomeSource={handleDeleteIncomeSource}
          />

          <ExpenditureSection
            elements={elements}
            expenditure={expenditure}
            setExpenditure={setExpenditure}
            amount={amount}
            setAmount={setAmount}
            handleAddElement={handleAddElement}
            elementError={elementError}
            handleDeleteElement={handleDeleteElement}
          />

          <KeywordsSection
            keywords={keywords}
            newKeywordsInput={newKeywordsInput}
            setNewKeywordsInput={setNewKeywordsInput}
            keywordError={keywordError}
            handleReplaceKeywords={handleReplaceKeywords}
          />
        </div>
      )}
    </div>
  );
}
