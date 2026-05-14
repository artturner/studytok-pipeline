'use client';

import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Filter, X, ChevronDown } from 'lucide-react';
import { cn } from '@/lib/utils';
import type { Difficulty } from '@/lib/types';

interface FilterPanelProps {
  availableDifficulties: Difficulty[];
  availableSections: string[];
  availableTopics: string[];
  selectedDifficulties: Difficulty[];
  selectedSections: string[];
  selectedTopics: string[];
  onToggleDifficulty: (difficulty: Difficulty) => void;
  onToggleSection: (section: string) => void;
  onToggleTopic: (topic: string) => void;
  onClearFilters: () => void;
}

export default function FilterPanel({
  availableDifficulties,
  availableSections,
  availableTopics,
  selectedDifficulties,
  selectedSections,
  selectedTopics,
  onToggleDifficulty,
  onToggleSection,
  onToggleTopic,
  onClearFilters,
}: FilterPanelProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [expandedSection, setExpandedSection] = useState<string | null>(null);

  const activeFilterCount =
    selectedDifficulties.length + selectedSections.length + selectedTopics.length;

  const getDifficultyColor = (difficulty: Difficulty) => {
    switch (difficulty) {
      case 'easy':
        return 'bg-green-500/20 text-green-700 dark:text-green-300 border-green-500/50';
      case 'medium':
        return 'bg-yellow-500/20 text-yellow-700 dark:text-yellow-300 border-yellow-500/50';
      case 'hard':
        return 'bg-red-500/20 text-red-700 dark:text-red-300 border-red-500/50';
    }
  };

  return (
    <>
      {/* Filter Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="fixed top-4 right-4 z-50 flex items-center gap-2 px-4 py-2 bg-white dark:bg-gray-800 rounded-full shadow-lg border border-gray-200 dark:border-gray-700 hover:shadow-xl transition-shadow"
      >
        <Filter className="w-5 h-5 text-primary-500" />
        <span className="font-medium text-gray-900 dark:text-white">
          Filters
        </span>
        {activeFilterCount > 0 && (
          <span className="flex items-center justify-center w-6 h-6 rounded-full bg-primary-500 text-white text-xs font-bold">
            {activeFilterCount}
          </span>
        )}
      </button>

      {/* Filter Panel */}
      <AnimatePresence>
        {isOpen && (
          <>
            {/* Backdrop */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setIsOpen(false)}
              className="fixed inset-0 bg-black/50 z-40"
            />

            {/* Panel */}
            <motion.div
              initial={{ x: '100%' }}
              animate={{ x: 0 }}
              exit={{ x: '100%' }}
              transition={{ type: 'spring', damping: 25, stiffness: 200 }}
              className="fixed right-0 top-0 bottom-0 w-full max-w-md bg-white dark:bg-gray-800 shadow-2xl z-50 overflow-y-auto"
            >
              <div className="p-6">
                {/* Header */}
                <div className="flex items-center justify-between mb-6">
                  <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
                    Filters
                  </h2>
                  <button
                    onClick={() => setIsOpen(false)}
                    className="p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700"
                  >
                    <X className="w-6 h-6" />
                  </button>
                </div>

                {/* Clear All Button */}
                {activeFilterCount > 0 && (
                  <button
                    onClick={onClearFilters}
                    className="w-full mb-6 px-4 py-2 bg-gray-100 dark:bg-gray-700 rounded-lg text-sm font-medium text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
                  >
                    Clear All Filters
                  </button>
                )}

                {/* Difficulty Filter */}
                <FilterSection
                  title="Difficulty"
                  isExpanded={expandedSection === 'difficulty'}
                  onToggle={() =>
                    setExpandedSection(
                      expandedSection === 'difficulty' ? null : 'difficulty'
                    )
                  }
                >
                  <div className="space-y-2">
                    {availableDifficulties.map((difficulty) => (
                      <button
                        key={difficulty}
                        onClick={() => onToggleDifficulty(difficulty)}
                        className={cn(
                          'w-full px-4 py-2 rounded-lg text-left text-sm font-medium transition-all border-2',
                          selectedDifficulties.includes(difficulty)
                            ? getDifficultyColor(difficulty)
                            : 'bg-gray-50 dark:bg-gray-700/50 text-gray-700 dark:text-gray-300 border-transparent hover:bg-gray-100 dark:hover:bg-gray-700'
                        )}
                      >
                        {difficulty.charAt(0).toUpperCase() + difficulty.slice(1)}
                      </button>
                    ))}
                  </div>
                </FilterSection>

                {/* Section Filter */}
                <FilterSection
                  title="Sections"
                  isExpanded={expandedSection === 'sections'}
                  onToggle={() =>
                    setExpandedSection(
                      expandedSection === 'sections' ? null : 'sections'
                    )
                  }
                >
                  <div className="space-y-2 max-h-64 overflow-y-auto">
                    {availableSections.map((section) => (
                      <button
                        key={section}
                        onClick={() => onToggleSection(section)}
                        className={cn(
                          'w-full px-4 py-2 rounded-lg text-left text-sm font-medium transition-all',
                          selectedSections.includes(section)
                            ? 'bg-primary-500/20 text-primary-700 dark:text-primary-300'
                            : 'bg-gray-50 dark:bg-gray-700/50 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
                        )}
                      >
                        {section}
                      </button>
                    ))}
                  </div>
                </FilterSection>

                {/* Topic Filter */}
                <FilterSection
                  title="Topics"
                  isExpanded={expandedSection === 'topics'}
                  onToggle={() =>
                    setExpandedSection(
                      expandedSection === 'topics' ? null : 'topics'
                    )
                  }
                >
                  <div className="space-y-2 max-h-64 overflow-y-auto">
                    {availableTopics.map((topic) => (
                      <button
                        key={topic}
                        onClick={() => onToggleTopic(topic)}
                        className={cn(
                          'w-full px-4 py-2 rounded-lg text-left text-sm font-medium transition-all',
                          selectedTopics.includes(topic)
                            ? 'bg-primary-500/20 text-primary-700 dark:text-primary-300'
                            : 'bg-gray-50 dark:bg-gray-700/50 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
                        )}
                      >
                        {topic}
                      </button>
                    ))}
                  </div>
                </FilterSection>
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </>
  );
}

function FilterSection({
  title,
  isExpanded,
  onToggle,
  children,
}: {
  title: string;
  isExpanded: boolean;
  onToggle: () => void;
  children: React.ReactNode;
}) {
  return (
    <div className="mb-4">
      <button
        onClick={onToggle}
        className="w-full flex items-center justify-between p-3 rounded-lg bg-gray-50 dark:bg-gray-700/50 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
      >
        <span className="font-semibold text-gray-900 dark:text-white">
          {title}
        </span>
        <motion.div
          animate={{ rotate: isExpanded ? 180 : 0 }}
          transition={{ duration: 0.2 }}
        >
          <ChevronDown className="w-5 h-5 text-gray-500" />
        </motion.div>
      </button>

      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden"
          >
            <div className="pt-3">{children}</div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
