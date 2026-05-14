'use client';

import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Eye, EyeOff, Check } from 'lucide-react';
import type { ClozeQuestion } from '@/lib/types';
import { cn, getDifficultyColor, parseClozeText } from '@/lib/utils';

interface ClozeCardProps {
  question: ClozeQuestion;
  onComplete: () => void;
}

export default function ClozeCard({ question, onComplete }: ClozeCardProps) {
  const [showAnswer, setShowAnswer] = useState(false);
  const { before, answer, after } = parseClozeText(question.cloze_text);

  // If there's no valid cloze text, show an error state
  if (!question.cloze_text) {
    return (
      <div className="flex flex-col h-full p-6 items-center justify-center">
        <div className="text-center">
          <div className="text-6xl mb-4">⚠️</div>
          <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-2">
            Invalid Question
          </h3>
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            This cloze question is missing required data.
          </p>
          <p className="text-xs text-gray-500 dark:text-gray-500">
            Question ID: {question.id}
          </p>
        </div>
      </div>
    );
  }

  const handleReveal = () => {
    setShowAnswer(true);
    setTimeout(() => {
      onComplete();
    }, 2000);
  };

  return (
    <div className="flex flex-col h-full p-6 space-y-4 overflow-y-auto">
      {/* Header */}
      <div className="flex items-start justify-between gap-4 flex-shrink-0">
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-2">
            <span className={cn(
              'px-3 py-1 rounded-full text-xs font-medium',
              getDifficultyColor(question.difficulty)
            )}>
              {question.difficulty}
            </span>
            <span className="px-3 py-1 rounded-full text-xs font-medium bg-purple-500/20 text-purple-700 dark:text-purple-300">
              Fill-in-Blank
            </span>
          </div>
          <p className="text-sm text-gray-600 dark:text-gray-400">
            {question.topic}
          </p>
        </div>
      </div>

      {/* Cloze Text */}
      <div className="flex-1 flex items-center justify-center">
        <div className="text-center max-w-2xl">
          <p className="text-xl font-medium text-gray-900 dark:text-white leading-relaxed">
            {before}
            <span className="relative inline-block mx-2">
              <AnimatePresence mode="wait">
                {!showAnswer ? (
                  <motion.span
                    key="blank"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="inline-block min-w-[120px] px-4 py-2 bg-gradient-to-r from-primary-400 to-primary-600 dark:from-primary-600 dark:to-primary-800 rounded-lg text-white font-bold"
                  >
                    ?????
                  </motion.span>
                ) : (
                  <motion.span
                    key="answer"
                    initial={{ scale: 0.8, opacity: 0 }}
                    animate={{ scale: 1, opacity: 1 }}
                    transition={{ type: "spring", stiffness: 200, damping: 15 }}
                    className="inline-block px-4 py-2 bg-green-500 dark:bg-green-600 rounded-lg text-white font-bold"
                  >
                    {answer}
                  </motion.span>
                )}
              </AnimatePresence>
            </span>
            {after}
          </p>
        </div>
      </div>

      {/* Hint or Answer Section */}
      <div className="space-y-4 flex-shrink-0">
        <AnimatePresence>
          {showAnswer && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 20 }}
              className="p-4 rounded-xl bg-green-50 dark:bg-green-900/20 border-2 border-green-200 dark:border-green-800"
            >
              <div className="flex items-start gap-3">
                <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" />
                <div>
                  <p className="font-semibold text-green-900 dark:text-green-100 mb-1">
                    Correct Answer
                  </p>
                  <p className="text-sm text-green-800 dark:text-green-200">
                    The answer is: <span className="font-bold">{answer}</span>
                  </p>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Reveal Button */}
        {!showAnswer && (
          <motion.button
            whileTap={{ scale: 0.95 }}
            onClick={handleReveal}
            className="w-full p-4 rounded-xl bg-gradient-to-r from-primary-500 to-primary-600 hover:from-primary-600 hover:to-primary-700 text-white font-semibold shadow-lg hover:shadow-xl transition-all duration-200"
          >
            <div className="flex items-center justify-center gap-2">
              <Eye className="w-5 h-5" />
              <span>Reveal Answer</span>
            </div>
          </motion.button>
        )}
      </div>

      {/* Context Information */}
      <div className="pt-4 border-t border-gray-200 dark:border-gray-700 flex-shrink-0">
        <div className="flex items-center justify-between text-xs text-gray-500 dark:text-gray-400">
          <span>{question.section}</span>
          <span>{question.lesson}</span>
        </div>
      </div>
    </div>
  );
}
