'use client';

import { useEffect, useState } from 'react';
import { useStore } from '@/lib/store';
import { useClassStore, initFirebaseSync } from '@/lib/classStore';
import { loadQuestions, getUniqueValues } from '@/lib/utils';
import CardSwiper from '@/components/CardSwiper';
import ProgressBar from '@/components/ProgressBar';
import FilterPanel from '@/components/FilterPanel';
import DarkModeToggle from '@/components/DarkModeToggle';
import StudentPicker from '@/components/StudentPicker';
import ClassManager from '@/components/ClassManager';
import Leaderboard from '@/components/Leaderboard';
import GradeReport from '@/components/GradeReport';
import { Loader2 } from 'lucide-react';
import type { Difficulty } from '@/lib/types';

type View = 'picker' | 'study' | 'manage' | 'leaderboard' | 'report';

export default function Home() {
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [view, setView] = useState<View>('picker');

  const {
    allQuestions,
    filteredQuestions,
    currentIndex,
    activeStudentId,
    selectedDifficulties,
    selectedSections,
    selectedTopics,
    progress,
    setQuestions,
    setActiveStudent,
    nextCard,
    previousCard,
    toggleDifficulty,
    toggleSection,
    toggleTopic,
    clearFilters,
    markCorrect,
    markIncorrect,
  } = useStore();

  const { students, recordAttempt, initialized: classInitialized } = useClassStore();

  // Subscribe to Firebase class data
  useEffect(() => {
    const unsub = initFirebaseSync();
    return unsub;
  }, []);

  // Load questions once on mount
  useEffect(() => {
    async function loadData() {
      try {
        setIsLoading(true);
        const questions = await loadQuestions();
        if (questions.length === 0) {
          setError('No questions found. Ensure questions_mobile.json exists in the public folder.');
          return;
        }
        setQuestions(questions);
        setError(null);
      } catch (err) {
        console.error('Failed to load questions:', err);
        setError('Failed to load questions. Check the console for details.');
      } finally {
        setIsLoading(false);
      }
    }
    loadData();
  }, [setQuestions]);

  const handleSelectStudent = (studentId: string) => {
    setActiveStudent(studentId);
    setView('study');
  };

  const handleCorrect = (questionId: string) => {
    markCorrect(questionId);
    if (activeStudentId) recordAttempt(activeStudentId, questionId, true);
  };

  const handleIncorrect = (questionId: string) => {
    // markIncorrect also appends the question to the end of the queue
    markIncorrect(questionId);
    if (activeStudentId) recordAttempt(activeStudentId, questionId, false);
  };

  const activeStudent = students.find((s) => s.id === activeStudentId);
  const studentName = activeStudent
    ? `${activeStudent.firstName} ${activeStudent.lastName}`
    : undefined;

  const availableDifficulties: Difficulty[] = ['easy', 'medium', 'hard'];
  const availableSections = getUniqueValues(allQuestions, 'section');
  const availableTopics = getUniqueValues(allQuestions, 'topic');

  const correctCount = progress.questionsCorrect.size;
  const incorrectCount = progress.questionsIncorrect.size;

  // ── Loading / error screens ──────────────────────────────────────────────
  if (isLoading) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-12 h-12 text-primary-500 animate-spin mx-auto mb-4" />
          <p className="text-gray-600 dark:text-gray-400">Loading questions…</p>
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

  // ── View router ──────────────────────────────────────────────────────────
  if (view === 'picker') {
    if (!classInitialized) {
      return (
        <div className="h-full flex items-center justify-center">
          <div className="text-center">
            <Loader2 className="w-10 h-10 text-primary-500 animate-spin mx-auto mb-3" />
            <p className="text-sm text-gray-500 dark:text-gray-400">Connecting…</p>
          </div>
        </div>
      );
    }
    return (
      <StudentPicker
        onSelectStudent={handleSelectStudent}
        onTeacherMode={() => setView('manage')}
      />
    );
  }

  if (view === 'manage') {
    return (
      <ClassManager
        onBack={() => setView('picker')}
        onLeaderboard={() => setView('leaderboard')}
        onGradeReport={() => setView('report')}
      />
    );
  }

  if (view === 'leaderboard') {
    return <Leaderboard onBack={() => setView('manage')} />;
  }

  if (view === 'report') {
    return <GradeReport onBack={() => setView('manage')} />;
  }

  // ── Study view ───────────────────────────────────────────────────────────
  if (filteredQuestions.length === 0 && allQuestions.length > 0) {
    return (
      <div className="h-full flex flex-col">
        <ProgressBar
          current={currentIndex}
          total={allQuestions.length}
          correct={correctCount}
          incorrect={incorrectCount}
          streak={progress.streak}
          studentName={studentName}
          onBack={() => setView('picker')}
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
        studentName={studentName}
        onBack={() => setView('picker')}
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
      <DarkModeToggle />
      <CardSwiper
        questions={filteredQuestions}
        currentIndex={currentIndex}
        onNext={nextCard}
        onPrevious={previousCard}
        onCorrect={handleCorrect}
        onIncorrect={handleIncorrect}
        onComplete={handleCorrect}
      />
    </div>
  );
}
