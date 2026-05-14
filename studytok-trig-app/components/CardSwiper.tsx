'use client';

import { useState } from 'react';
import { motion, AnimatePresence, PanInfo } from 'framer-motion';
import { ChevronLeft, ChevronRight, RotateCcw } from 'lucide-react';
import type { Question } from '@/lib/types';
import MCQCard from './MCQCard';
import ClozeCard from './ClozeCard';

interface CardSwiperProps {
  questions: Question[];
  currentIndex: number;
  onNext: () => void;
  onPrevious: () => void;
  onCorrect: (questionId: string) => void;
  onIncorrect: (questionId: string) => void;
  onComplete: (questionId: string) => void;
}

export default function CardSwiper({
  questions,
  currentIndex,
  onNext,
  onPrevious,
  onCorrect,
  onIncorrect,
  onComplete,
}: CardSwiperProps) {
  const [direction, setDirection] = useState<'left' | 'right' | null>(null);
  const currentQuestion = questions[currentIndex];

  if (!currentQuestion) {
    return (
      <div className="flex-1 flex items-center justify-center p-6">
        <div className="text-center">
          <RotateCcw className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
            No questions available
          </h2>
          <p className="text-gray-600 dark:text-gray-400">
            Try adjusting your filters or load a question bank
          </p>
        </div>
      </div>
    );
  }

  const handleDragEnd = (info: PanInfo) => {
    const swipeThreshold = 100;
    const velocityThreshold = 500;

    if (
      info.offset.x > swipeThreshold ||
      info.velocity.x > velocityThreshold
    ) {
      // Swipe right - previous
      if (currentIndex > 0) {
        setDirection('right');
        setTimeout(() => {
          onPrevious();
          setDirection(null);
        }, 200);
      }
    } else if (
      info.offset.x < -swipeThreshold ||
      info.velocity.x < -velocityThreshold
    ) {
      // Swipe left - next
      if (currentIndex < questions.length - 1) {
        setDirection('left');
        setTimeout(() => {
          onNext();
          setDirection(null);
        }, 200);
      }
    }
  };

  const slideVariants = {
    enter: (direction: 'left' | 'right' | null) => ({
      x: direction === 'left' ? 1000 : direction === 'right' ? -1000 : 0,
      opacity: 0,
    }),
    center: {
      x: 0,
      opacity: 1,
    },
    exit: (direction: 'left' | 'right' | null) => ({
      x: direction === 'left' ? -1000 : direction === 'right' ? 1000 : 0,
      opacity: 0,
    }),
  };

  const handleCorrect = () => {
    onCorrect(currentQuestion.id);
  };

  const handleIncorrect = () => {
    onIncorrect(currentQuestion.id);
  };

  const handleClozeComplete = () => {
    onComplete(currentQuestion.id);
  };

  return (
    <div className="flex-1 flex flex-col relative overflow-hidden">
      {/* Card Container */}
      <div className="flex-1 relative">
        <AnimatePresence mode="wait" custom={direction}>
          <motion.div
            key={currentQuestion.id}
            custom={direction}
            variants={slideVariants}
            initial="enter"
            animate="center"
            exit="exit"
            transition={{
              x: { type: 'spring', stiffness: 300, damping: 30 },
              opacity: { duration: 0.2 },
            }}
            drag="x"
            dragConstraints={{ left: 0, right: 0 }}
            dragElastic={0.7}
            onDragEnd={(_, info) => handleDragEnd(info)}
            className="absolute inset-0 will-change-transform"
          >
            <div className="h-full max-w-2xl mx-auto">
              <div className="h-full bg-white dark:bg-gray-800 rounded-2xl shadow-xl border border-gray-200 dark:border-gray-700 overflow-hidden">
                {currentQuestion.type === 'multiple_choice' ? (
                  <MCQCard
                    question={currentQuestion}
                    onCorrect={handleCorrect}
                    onIncorrect={handleIncorrect}
                  />
                ) : (
                  <ClozeCard
                    question={currentQuestion}
                    onComplete={handleClozeComplete}
                  />
                )}
              </div>
            </div>
          </motion.div>
        </AnimatePresence>
      </div>

      {/* Navigation Buttons */}
      <div className="flex items-center justify-between px-6 py-4 bg-white dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700 safe-bottom">
        <button
          onClick={() => {
            if (currentIndex > 0) {
              setDirection('right');
              setTimeout(() => {
                onPrevious();
                setDirection(null);
              }, 200);
            }
          }}
          disabled={currentIndex === 0}
          className="flex items-center justify-center w-12 h-12 rounded-full bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 disabled:opacity-30 disabled:cursor-not-allowed hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
        >
          <ChevronLeft className="w-6 h-6" />
        </button>

        <div className="text-sm font-medium text-gray-600 dark:text-gray-400">
          Swipe to navigate
        </div>

        <button
          onClick={() => {
            if (currentIndex < questions.length - 1) {
              setDirection('left');
              setTimeout(() => {
                onNext();
                setDirection(null);
              }, 200);
            }
          }}
          disabled={currentIndex === questions.length - 1}
          className="flex items-center justify-center w-12 h-12 rounded-full bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 disabled:opacity-30 disabled:cursor-not-allowed hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
        >
          <ChevronRight className="w-6 h-6" />
        </button>
      </div>
    </div>
  );
}
