'use client';

import { useEffect, useState } from 'react';
import { useStore } from '@/lib/store';
import { loadQuestions, getUniqueValues } from '@/lib/utils';
import CardSwiper from '@/components/CardSwiper';
import ProgressBar from '@/components/ProgressBar';
import FilterPanel from '@/components/FilterPanel';
import DarkModeToggle from '@/components/DarkModeToggle';
import ShuffleToggle from '@/components/ShuffleToggle';
import { Loader2 } from 'lucide-react';
import type { Difficulty } from '@/lib/types';

export default function Home() {
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const {
    allQuestions,
    filteredQuestions,
    currentIndex,
    selectedDifficulties,
    selectedSections,
    selectedTopics,
    shuffleMode,
    progress,
    setQuestions,
    nextCard,
    previousCard,
    toggleDifficulty,
    toggleSection,
    toggleTopic,
    clearFilters,
    toggleShuffleMode,
    markCorrect,
    markIncorrect,
  } = useStore();

  // Load questions on mount
  useEffect(() => {
    async function loadData() {
      try {
        setIsLoading(true);
        const questions = await loadQuestions();

        if (questions.length === 0) {
          setError('No questions found. Please ensure questions_mobile.json exists in the public folder.');
          return;
        }

        setQuestions(questions);
        setError(null);
      } catch (err) {
        console.error('Failed to load questions:', err);
        setError('Failed to load questions. Please check the console for details.');
      } finally {
        setIsLoading(false);
      }
    }

    loadData();
  }, [setQuestions]);

  // Calculate available filter options
  const availableDifficulties: Difficulty[] = ['easy', 'medium', 'hard'];
  const availableSections = getUniqueValues(allQuestions, 'section');
  const availableTopics = getUniqueValues(allQuestions, 'topic');

  // Calculate progress stats
  const correctCount = progress.questionsCorrect.size;
  const incorrectCount = progress.questionsIncorrect.size;

  if (isLoading) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-12 h-12 text-primary-500 animate-spin mx-auto mb-4" />
          <p className="text-gray-600 dark:text-gray-400">Loading questions...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="h-full flex items-center justify-center p-6">
        <div className="text-center max-w-md">
          <div className="text-6xl mb-4">⚠️</div>
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
            Error Loading Questions
          </h2>
          <p className="text-gray-600 dark:text-gray-400 mb-4">{error}</p>
          <button
            onClick={() => window.location.reload()}
            className="px-6 py-3 bg-primary-500 hover:bg-primary-600 text-white font-semibold rounded-lg transition-colors"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  if (filteredQuestions.length === 0 && allQuestions.length > 0) {
    return (
      <div className="h-full flex flex-col">
        <ProgressBar
          current={currentIndex}
          total={allQuestions.length}
          correct={correctCount}
          incorrect={incorrectCount}
          streak={progress.streak}
        />

        <FilterPanel
          availableDifficulties={availableDifficulties}
          availableSections={availableSections}
          availableTopics={availableTopics}
          selectedDifficulties={selectedDifficulties}
          selectedSections={selectedSections}
          selectedTopics={selectedTopics}
          onToggleDifficulty={toggleDifficulty}
          onToggleSection={toggleSection}
          onToggleTopic={toggleTopic}
          onClearFilters={clearFilters}
        />

        <ShuffleToggle isShuffled={shuffleMode} onToggle={toggleShuffleMode} />
        <DarkModeToggle />

        <div className="flex-1 flex items-center justify-center p-6">
          <div className="text-center">
            <div className="text-6xl mb-4">🔍</div>
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
              No Questions Match Filters
            </h2>
            <p className="text-gray-600 dark:text-gray-400 mb-6">
              Try adjusting your filters to see more questions
            </p>
            <button
              onClick={clearFilters}
              className="px-6 py-3 bg-primary-500 hover:bg-primary-600 text-white font-semibold rounded-lg transition-colors"
            >
              Clear All Filters
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      <ProgressBar
        current={currentIndex}
        total={filteredQuestions.length}
        correct={correctCount}
        incorrect={incorrectCount}
        streak={progress.streak}
      />

      <FilterPanel
        availableDifficulties={availableDifficulties}
        availableSections={availableSections}
        availableTopics={availableTopics}
        selectedDifficulties={selectedDifficulties}
        selectedSections={selectedSections}
        selectedTopics={selectedTopics}
        onToggleDifficulty={toggleDifficulty}
        onToggleSection={toggleSection}
        onToggleTopic={toggleTopic}
        onClearFilters={clearFilters}
      />

      <ShuffleToggle isShuffled={shuffleMode} onToggle={toggleShuffleMode} />
      <DarkModeToggle />

      <CardSwiper
        questions={filteredQuestions}
        currentIndex={currentIndex}
        onNext={nextCard}
        onPrevious={previousCard}
        onCorrect={markCorrect}
        onIncorrect={markIncorrect}
        onComplete={markCorrect}
      />
    </div>
  );
}
