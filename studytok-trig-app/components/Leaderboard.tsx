'use client';

import { ArrowLeft, Trophy, Medal } from 'lucide-react';
import { useClassStore } from '@/lib/classStore';

interface LeaderboardProps {
  onBack: () => void;
}

export default function Leaderboard({ onBack }: LeaderboardProps) {
  const getSortedByAttempts = useClassStore((s) => s.getSortedByAttempts);
  const entries = getSortedByAttempts()
    .filter((e) => e.stats.totalAttempts > 0)
    .slice(0, 10);

  const medalColors = ['text-yellow-500', 'text-gray-400', 'text-amber-600'];
  const rankBg = [
    'bg-yellow-50 dark:bg-yellow-900/20 border-yellow-200 dark:border-yellow-800',
    'bg-gray-50 dark:bg-gray-700/30 border-gray-200 dark:border-gray-700',
    'bg-amber-50 dark:bg-amber-900/20 border-amber-200 dark:border-amber-800',
  ];

  return (
    <div className="h-full flex flex-col bg-gray-50 dark:bg-gray-900">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 p-4">
        <div className="flex items-center gap-2">
          <button
            onClick={onBack}
            className="p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
          >
            <ArrowLeft className="w-5 h-5 text-gray-600 dark:text-gray-400" />
          </button>
          <Trophy className="w-5 h-5 text-yellow-500" />
          <h1 className="text-lg font-bold text-gray-900 dark:text-white">Leaderboard</h1>
        </div>
        <p className="text-xs text-gray-500 dark:text-gray-400 mt-1 ml-11">
          Top 10 by questions attempted
        </p>
      </div>

      {/* List */}
      <div className="flex-1 overflow-y-auto p-4">
        {entries.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <Trophy className="w-14 h-14 text-gray-300 dark:text-gray-600 mb-3" />
            <p className="text-gray-500 dark:text-gray-400 text-sm">
              No activity yet — students need to answer questions first.
            </p>
          </div>
        ) : (
          <div className="space-y-2 max-w-lg mx-auto">
            {entries.map(({ student, stats }, index) => {
              const pct =
                stats.totalAttempts > 0
                  ? Math.round((stats.totalCorrect / stats.totalAttempts) * 100)
                  : 0;

              return (
                <div
                  key={student.id}
                  className={`flex items-center gap-3 p-4 rounded-xl border ${rankBg[index] ?? 'bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700'}`}
                >
                  {/* Rank */}
                  <div className="w-8 text-center flex-shrink-0">
                    {index < 3 ? (
                      <Medal className={`w-6 h-6 mx-auto ${medalColors[index]}`} />
                    ) : (
                      <span className="text-sm font-bold text-gray-400">{index + 1}</span>
                    )}
                  </div>

                  {/* Avatar */}
                  <div className="w-10 h-10 rounded-full bg-primary-500/20 flex items-center justify-center text-primary-700 dark:text-primary-300 font-bold text-sm flex-shrink-0">
                    {student.firstName[0]}{student.lastName[0]}
                  </div>

                  {/* Name + accuracy */}
                  <div className="flex-1 min-w-0">
                    <p className="font-semibold text-gray-900 dark:text-white text-sm truncate">
                      {student.firstName} {student.lastName}
                    </p>
                    <p className="text-xs text-gray-500 dark:text-gray-400">{pct}% correct</p>
                  </div>

                  {/* Attempts count */}
                  <div className="text-right flex-shrink-0">
                    <p className="text-2xl font-bold text-primary-600 dark:text-primary-400 leading-none">
                      {stats.totalAttempts}
                    </p>
                    <p className="text-xs text-gray-500 dark:text-gray-400">attempts</p>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
