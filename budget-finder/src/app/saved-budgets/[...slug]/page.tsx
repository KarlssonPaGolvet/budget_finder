'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useSearchParams } from 'next/navigation';
import Link from 'next/link';
import BudgetHeader from '@/components/budget/BudgetHeader';
import AmountSection from '@/components/budget/AmountSection';
import IncomeSection from '@/components/budget/IncomeSection';
import ExpenditureSection from '@/components/budget/ExpenditureSection';
import KeywordsSection from '@/components/budget/KeywordsSection';
import Navbar from '@/components/Navbar';
import { getSavedBudget } from '@/utils/api';

export default function SavedBudgetPage() {
  const params = useParams();
  const slug = params.slug;
  const slugArray = Array.isArray(slug) ? slug : [slug];
  const savedName = slugArray[0];
  const path = slugArray.join('/');

  const searchParams = useSearchParams();
  const originalOwner = searchParams.get("original_owner");

  const [snapshot, setSnapshot] = useState<any | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = sessionStorage.getItem('token');
    if (!token || !savedName || !originalOwner) return;

    getSavedBudget(token, savedName, originalOwner)
      .then(res => {
        setSnapshot(res.snapshot);
        setError(null);
      })
      .catch(err => {
        console.error(err);
        setError('Failed to load saved budget.');
      })
      .finally(() => setLoading(false));
  }, [savedName, originalOwner]);

  const element = snapshot?.elements?.find((el: any) => el.path === path);
  const childElements = snapshot?.elements?.filter((el: any) => el.parent_path === path) || [];
  const incomeSources = snapshot?.income_sources?.filter((s: any) => s.path === path) || [];
  const isTopLevel = path === savedName;
  const currentName = slugArray[slugArray.length - 1];

  const totalIncome = incomeSources.reduce((sum: number, s: any) => sum + s.amount, 0);
  const totalExpenditures = childElements.reduce((sum: number, el: any) => sum + el.amount, 0);
  const amount = isTopLevel ? snapshot?.amount || 0 : element?.amount || 0;
  const remaining = amount + totalIncome - totalExpenditures;

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50">
      {/* Navigation bar */}      
      <Navbar />

      <div className="max-w-xl w-full mt-20 px-4 text-gray-700">
        {loading ? (
          <p className="text-center mt-10">Loading saved budget...</p>
        ) : error ? (
          <p className="text-red-500 text-center mt-10">{error}</p>
        ) : snapshot ? (
          <>
            <BudgetHeader
              currentName={currentName}
              lastUpdated={null} // No timestamp saved in snapshot
              elementStatus="public"
              handleToggleStatus={() => {}}
              readonly={true}
            />

            {slugArray.length > 1 && (
              <div className="flex gap-4 mb-4">
                <Link
                  href={`/saved-budgets/${slugArray.slice(0, -1).join('/')}?original_owner=${encodeURIComponent(originalOwner || '')}`}
                  className="text-blue-600 hover:underline"
                >
                  ← Back
                </Link>
                <Link
                  href={`/saved-budgets/${savedName}?original_owner=${encodeURIComponent(originalOwner || '')}`}
                  className="text-blue-600 hover:underline"
                >
                  ⬆ Back to top
                </Link>
              </div>
            )}
            {slugArray.length === 1 && (
              <div className="mb-4">
                  <Link
                  href="/budgets"
                  className="text-blue-600 hover:underline"
                  >
                  ← Back to My Budgets
                  </Link>
              </div>
            )}

            <KeywordsSection
              keywords={snapshot.keywords}
              newKeywordsInput=""
              setNewKeywordsInput={() => {}}
              keywordError=""
              handleReplaceKeywords={() => {}}
              readonly={true}
            />

            <AmountSection
              Other={amount}
              incomeSources={incomeSources}
              elements={childElements}
              newTotal=""
              setNewTotal={() => {}}
              handleTotalSubmit={() => {}}
              readonly={true}
              isRoot={isTopLevel}
            />

            <IncomeSection
              incomeSources={incomeSources}
              incomeName=""
              setIncomeName={() => {}}
              incomeAmount=""
              setIncomeAmount={() => {}}
              handleAddIncomeSource={() => {}}
              handleDeleteIncomeSource={() => {}}
              readonly={true}
            />

            <ExpenditureSection
              elements={childElements}
              expenditure=""
              setExpenditure={() => {}}
              amount=""
              setAmount={() => {}}
              handleAddElement={() => {}}
              elementError=""
              handleDeleteElement={() => {}}
              query={null}
              ownerEmail={originalOwner}
              readonly={true}
              basePath="saved-budgets"
            />
          </>
        ) : null}
      </div>
    </div>
  );
}
