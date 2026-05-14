'use client';

import { motion } from 'framer-motion';
import { Trophy, Target, Flame, ArrowLeft } from 'lucide-react';

interface ProgressBarProps {
  current: number;
  total: number;
  correct: number;
  incorrect: number;
  streak?: number;
  studentName?: string;
  onBack?: () => void;
}

export default function ProgressBar({
  current,
  total,
  correct,
  incorrect,
  streak = 0,
  studentName,
  onBack,
}: ProgressBarProps) {
  const progress = total > 0 ? (current / total) * 100 : 0;
  const accuracy =
    correct + incorrect > 0 ? (correct / (correct + incorrect)) * 100 : 0;

  return (
    <div className="w-full bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 safe-top">
      {/* Student name row */}
      {studentName && (
        <div className="flex items-center gap-2 px-4 pt-2 pb-1">
          {onBack && (
            <button
              onClick={onBack}
              className="p-1.5 -ml-1 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors flex-shrink-0"
              title="Back to student picker"
            >
              <ArrowLeft className="w-4 h-4 text-gray-500 dark:text-gray-400" />
            </button>
          )}
          <span className="text-sm font-semibold text-gray-900 dark:text-white truncate">
            {studentName}
          </span>
        </div>
      )}

      <div className="px-4 py-2">
        {/* Stats row */}
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center gap-4 text-xs">
            <div className="flex items-center gap-1">
              <Target className="w-4 h-4 text-primary-500" />
              <span className="font-semibold text-gray-900 dark:text-white">
                {current + 1} / {total}
              </span>
            </div>

            {correct + incorrect > 0 && (
              <div className="flex items-center gap-1">
                <Trophy className="w-4 h-4 text-green-500" />
                <span className="font-semibold text-gray-900 dark:text-white">
                  {accuracy.toFixed(0)}%
                </span>
              </div>
            )}

            {streak > 0 && (
              <div className="flex items-center gap-1">
                <Flame className="w-4 h-4 text-orange-500" />
                <span className="font-semibold text-gray-900 dark:text-white">{streak}</span>
              </div>
            )}
          </div>

          <div className="flex items-center gap-2 text-xs font-medium">
            {correct > 0 && (
              <span className="text-green-600 dark:text-green-400">+{correct}</span>
            )}
            {incorrect > 0 && (
              <span className="text-red-600 dark:text-red-400">-{incorrect}</span>
            )}
          </div>
        </div>

        {/* Progress bar */}
        <div className="h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
          <motion.div
            className="h-full bg-gradient-to-r from-primary-500 to-primary-600"
            initial={{ width: 0 }}
            animate={{ width: `${progress}%` }}
            transition={{ duration: 0.5, ease: 'easeOut' }}
          />
        </div>
      </div>
    </div>
  );
}
