'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useSearchParams } from 'next/navigation';
import { socket } from '@/utils/socket';
import Navbar from '@/components/Navbar';
import BudgetHeader from '@/components/budget/BudgetHeader';
import AmountSection from '@/components/budget/AmountSection';
import ExpenditureSection from '@/components/budget/ExpenditureSection';
import IncomeSection from '@/components/budget/IncomeSection';
import KeywordsSection from '@/components/budget/KeywordsSection';
import {
  getBudgetElementAmount,
  getBudgetElementsByParent,
  getIncomeSources,
  getKeywords,
  getLastUpdated,
  getBudgetElementStatus,
  getBudgetElementStatusFromEmail
} from '@/utils/api';

export default function BudgetPageInvited() {
  const slug = useParams().slug as string[];
  const searchParams = useSearchParams();
  const ownerEmail = searchParams.get('owner');
  const role = searchParams.get('role');

  const path = slug.join('/');
  const currentName = slug[slug.length - 1];
  const parentPath = slug.length > 1 ? slug.slice(0, -1).join('/') : null;
  const backPath = parentPath ? `/invited/${parentPath}?owner=${ownerEmail}&role=${role}` : '/';

  const [amount, setAmount] = useState<number>(0);
  const [elements, setElements] = useState<any[]>([]);
  const [incomeSources, setIncomeSources] = useState<any[]>([]);
  const [keywords, setKeywords] = useState<string[]>([]);
  const [lastUpdated, setLastUpdated] = useState<string>('');
  const [elementStatus, setElementStatus] = useState<'public' | 'private'>('private');
  const [loading, setLoading] = useState(true);

  const isReadonly = role !== 'editor';

  useEffect(() => {
    const token = sessionStorage.getItem('token');
    if (!token || !ownerEmail) return;
    const roomId = `${ownerEmail}:${slug[0]}`;

    const fetchData = async () => {
      try {
        const { amount } = await getBudgetElementAmount(token, slug[0], path, ownerEmail);
        setAmount(amount);

        const { elements } = await getBudgetElementsByParent(token, slug[0], path, ownerEmail);
        setElements(elements);

        const { income_sources } = await getIncomeSources(token, slug[0], path, ownerEmail);
        setIncomeSources(income_sources);

        const { keywords } = await getKeywords(token, slug[0], ownerEmail);
        setKeywords(keywords);

        const { last_updated } = await getLastUpdated(token, slug[0], ownerEmail);
        setLastUpdated(last_updated);

        const { status } = await getBudgetElementStatusFromEmail(ownerEmail, slug[0], path);
        setElementStatus(status);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
    socket.connect();

    socket.emit('join_budget', {
        budget_name: slug[0],
        owner_email: ownerEmail,
    });

    socket.on('budget_updated', fetchData); // When socket event fires, refresh UI

    return () => {
        socket.emit('leave_room', roomId); // Clean up on unmount
        socket.disconnect();
    };
  }, [slug, ownerEmail]);

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      <Navbar />

      {loading ? (
        <div className="flex-1 flex items-center justify-center text-gray-600 mt-20">
          Loading budget...
        </div>
      ) : (
        <div className="max-w-xl text-gray-700 w-full">
          <button onClick={() => window.history.back()} className="mb-4 mt-5 text-blue-600 hover:underline">
            ⬅ Back
          </button>

          {slug[0] !== currentName && (
            <button
              onClick={() =>
                location.href = `/invited-budget/${slug[0]}?owner=${encodeURIComponent(ownerEmail || '')}&role=${encodeURIComponent(role || '')}`
              }
              className="mb-4 ml-4 text-blue-600 hover:underline"
            >
              ⬆ Back to top
            </button>
          )}

          <BudgetHeader
            currentName={currentName}
            lastUpdated={lastUpdated}
            elementStatus={elementStatus}
            handleToggleStatus={() => {}}
          />

          <AmountSection
            Other={amount}
            incomeSources={incomeSources}
            elements={elements}
            newTotal={''}
            setNewTotal={() => {}}
            handleTotalSubmit={() => {}}
            isRoot={slug[0] === currentName}
            readonly={isReadonly}
          />

          <IncomeSection
            incomeSources={incomeSources}
            incomeName={''}
            setIncomeName={() => {}}
            incomeAmount={''}
            setIncomeAmount={() => {}}
            handleAddIncomeSource={() => {}}
            handleDeleteIncomeSource={() => {}}
            readonly={isReadonly}
          />

          <ExpenditureSection
            elements={elements}
            expenditure={''}
            setExpenditure={() => {}}
            amount={''}
            setAmount={() => {}}
            handleAddElement={() => {}}
            elementError={''}
            handleDeleteElement={() => {}}
            readonly={isReadonly}
            ownerEmail={ownerEmail}
            role={role}
            basePath="invited-budgets"
          />

          <KeywordsSection
            keywords={keywords}
            newKeywordsInput={''}
            setNewKeywordsInput={() => {}}
            keywordError={''}
            handleReplaceKeywords={() => {}}
            readonly={isReadonly}
          />
        </div>
      )}
    </div>
  );
}