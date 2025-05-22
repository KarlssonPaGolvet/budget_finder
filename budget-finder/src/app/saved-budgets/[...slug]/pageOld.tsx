'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useSearchParams } from 'next/navigation';
import Link from 'next/link';
import NavbarSignedIn from '@/components/NavbarSignedIn';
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
      <NavbarSignedIn />

      <div className="max-w-xl w-full mt-20 px-4 text-gray-700">
        {loading ? (
          <p className="text-center mt-10">Loading saved budget...</p>
        ) : error ? (
          <p className="text-red-500 text-center mt-10">{error}</p>
        ) : snapshot ? (
          <>
            <h1 className="text-3xl font-bold mb-2">Saved Budget: {currentName}</h1>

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

            <div className="mb-6">
              <h2 className="text-xl font-semibold mb-2">Keywords</h2>
              {snapshot.keywords.length > 0 ? (
                <div className="flex flex-wrap gap-2">
                  {snapshot.keywords.map((k: string, i: number) => (
                    <span key={i} className="px-3 py-1 bg-yellow-100 rounded-full text-sm">{k}</span>
                  ))}
                </div>
              ) : (
                <p className="text-gray-500">No keywords.</p>
              )}
            </div>

            <div className="mb-6">
              <h2 className="text-xl font-semibold mb-2">
                {isTopLevel ? 'Money from Previously' : 'Budgeted Amount'}
              </h2>
              <p>${amount.toFixed(2)}</p>
            </div>

            <div className="mb-6">
              <h2 className="text-xl font-semibold mb-2">Income Sources</h2>
              {incomeSources.length > 0 ? (
                <ul className="list-disc ml-5">
                  {incomeSources.map((src: any, i: number) => (
                    <li key={i}>{src.source_name}: ${src.amount.toFixed(2)}</li>
                  ))}
                </ul>
              ) : (
                <p className="text-gray-500">No income sources.</p>
              )}
            </div>

            <div className="mb-6">
              <h2 className="text-xl font-semibold mb-2">Expenditures</h2>
              {childElements.length > 0 ? (
                <ul className="space-y-2">
                  {childElements.map((el: any, i: number) => (
                    <li key={i} className="flex justify-between items-center">
                      <Link
                        href={`/saved-budgets/${el.path}?original_owner=${encodeURIComponent(originalOwner || '')}`}
                        className="text-blue-600 hover:underline"
                      >
                        {el.name} (${el.amount.toFixed(2)})
                      </Link>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-gray-500">No expenditures.</p>
              )}
            </div>

            <div className="mb-6">
              <h2 className="text-xl font-semibold mb-2">Remaining Amount</h2>
              <p className={remaining < 0 ? 'text-red-600 font-bold' : 'text-green-600 font-bold'}>
                ${remaining.toFixed(2)}
              </p>
            </div>
          </>
        ) : null}
      </div>
    </div>
  );
}
