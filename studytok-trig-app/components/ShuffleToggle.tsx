'use client';

import { Shuffle } from 'lucide-react';
import { motion } from 'framer-motion';
import { cn } from '@/lib/utils';

interface ShuffleToggleProps {
  isShuffled: boolean;
  onToggle: () => void;
}

export default function ShuffleToggle({ isShuffled, onToggle }: ShuffleToggleProps) {
  return (
    <button
      onClick={onToggle}
      className={cn(
        'fixed top-4 right-20 z-50 flex items-center gap-2 px-4 py-2 rounded-full shadow-lg border transition-all duration-200',
        isShuffled
          ? 'bg-primary-500 text-white border-primary-600 hover:bg-primary-600'
          : 'bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700 hover:shadow-xl'
      )}
    >
      <motion.div
        animate={{ rotate: isShuffled ? 360 : 0 }}
        transition={{ duration: 0.3 }}
      >
        <Shuffle className={cn(
          'w-5 h-5',
          isShuffled ? 'text-white' : 'text-gray-600 dark:text-gray-400'
        )} />
      </motion.div>
      <span className={cn(
        'font-medium text-sm',
        isShuffled ? 'text-white' : 'text-gray-900 dark:text-white'
      )}>
        {isShuffled ? 'Random' : 'Sequential'}
      </span>
    </button>
  );
}
