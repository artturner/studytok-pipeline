'use client';

import { useState, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Check, X } from 'lucide-react';
import type { MCQuestion } from '@/lib/types';
import { cn, getDifficultyColor, shuffleArray } from '@/lib/utils';

interface MCQCardProps {
  question: MCQuestion;
  onCorrect: () => void;
  onIncorrect: () => void;
}

export default function MCQCard({ question, onCorrect, onIncorrect }: MCQCardProps) {
  const [selectedAnswer, setSelectedAnswer] = useState<string | null>(null);
  const [showResult, setShowResult] = useState(false);

  // Shuffle options and re-label as A, B, C, D
  const { shuffledOptions, newCorrectAnswer } = useMemo(() => {
    const optionEntries = Object.entries(question.options);
    const shuffled = shuffleArray(optionEntries);

    // Re-label as A, B, C, D in the new order
    const letters = ['A', 'B', 'C', 'D'] as const;
    const relabeled = shuffled.map(([originalKey, value], index) => ({
      key: letters[index],
      value,
      originalKey,
    }));

    // Find which new letter has the correct answer
    const correctIndex = shuffled.findIndex(([key]) => key === question.correct_answer);
    const newCorrect = letters[correctIndex];

    return {
      shuffledOptions: relabeled,
      newCorrectAnswer: newCorrect,
    };
  }, [question.id, question.correct_answer, question.options]);

  const handleAnswer = (answer: string) => {
    if (showResult) return;

    setSelectedAnswer(answer);
    setShowResult(true);

    const isCorrect = answer === newCorrectAnswer;
    setTimeout(() => {
      if (isCorrect) {
        onCorrect();
      } else {
        onIncorrect();
      }
    }, 2000);
  };

  const isCorrect = selectedAnswer === newCorrectAnswer;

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
            <span className="px-3 py-1 rounded-full text-xs font-medium bg-primary-500/20 text-primary-700 dark:text-primary-300">
              MCQ
            </span>
          </div>
          <p className="text-sm text-gray-600 dark:text-gray-400">
            {question.topic}
          </p>
        </div>
      </div>

      {/* Question */}
      <div className="flex-shrink-0">
        <h2 className="text-lg md:text-xl font-semibold text-gray-900 dark:text-white mb-4">
          {question.question}
        </h2>

        {/* Options */}
        <div className="space-y-3">
          {shuffledOptions.map(({ key, value }) => {
            const isSelected = selectedAnswer === key;
            const isCorrectOption = key === newCorrectAnswer;
            const showAsCorrect = showResult && isCorrectOption;
            const showAsWrong = showResult && isSelected && !isCorrectOption;

            return (
              <motion.button
                key={key}
                onClick={() => handleAnswer(key)}
                disabled={showResult}
                whileTap={{ scale: 0.98 }}
                className={cn(
                  'w-full p-4 rounded-xl text-left transition-all duration-200',
                  'border-2 font-medium',
                  !showResult && !isSelected && 'border-gray-200 dark:border-gray-700 hover:border-primary-400 dark:hover:border-primary-500',
                  !showResult && isSelected && 'border-primary-500 bg-primary-50 dark:bg-primary-900/20',
                  showAsCorrect && 'border-green-500 bg-green-50 dark:bg-green-900/20',
                  showAsWrong && 'border-red-500 bg-red-50 dark:bg-red-900/20',
                  showResult && 'cursor-not-allowed'
                )}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-start gap-3">
                    <span className={cn(
                      'flex items-center justify-center w-8 h-8 rounded-lg text-sm font-bold flex-shrink-0',
                      !showResult && 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300',
                      showAsCorrect && 'bg-green-500 text-white',
                      showAsWrong && 'bg-red-500 text-white'
                    )}>
                      {key}
                    </span>
                    <span className="text-gray-900 dark:text-gray-100 pt-1">
                      {value}
                    </span>
                  </div>
                  <AnimatePresence>
                    {showAsCorrect && (
                      <motion.div
                        initial={{ scale: 0 }}
                        animate={{ scale: 1 }}
                        exit={{ scale: 0 }}
                      >
                        <Check className="w-6 h-6 text-green-600" />
                      </motion.div>
                    )}
                    {showAsWrong && (
                      <motion.div
                        initial={{ scale: 0 }}
                        animate={{ scale: 1 }}
                        exit={{ scale: 0 }}
                      >
                        <X className="w-6 h-6 text-red-600" />
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              </motion.button>
            );
          })}
        </div>
      </div>

      {/* Explanation */}
      <AnimatePresence>
        {showResult && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            className={cn(
              'p-4 rounded-xl flex-shrink-0',
              isCorrect ? 'bg-green-50 dark:bg-green-900/20 border-2 border-green-200 dark:border-green-800' : 'bg-red-50 dark:bg-red-900/20 border-2 border-red-200 dark:border-red-800'
            )}
          >
            <div className="flex items-start gap-3">
              {isCorrect ? (
                <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" />
              ) : (
                <X className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
              )}
              <div>
                <p className={cn(
                  'font-semibold mb-1',
                  isCorrect ? 'text-green-900 dark:text-green-100' : 'text-red-900 dark:text-red-100'
                )}>
                  {isCorrect ? 'Correct!' : 'Incorrect'}
                </p>
                <p className={cn(
                  'text-sm',
                  isCorrect ? 'text-green-800 dark:text-green-200' : 'text-red-800 dark:text-red-200'
                )}>
                  {question.explanation}
                </p>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
