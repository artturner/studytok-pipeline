import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { Question, Difficulty, UserProgress } from './types';
import { shuffleArray } from './utils';

interface AppStore {
  // Questions
  allQuestions: Question[];
  filteredQuestions: Question[];
  currentIndex: number;
  showAnswer: boolean;

  // Active student
  activeStudentId: string | null;

  // Filters
  selectedDifficulties: Difficulty[];
  selectedSections: string[];
  selectedTopics: string[];

  // Progress (current session)
  progress: UserProgress;

  // Actions
  setQuestions: (questions: Question[]) => void;
  setActiveStudent: (studentId: string | null) => void;
  setCurrentIndex: (index: number) => void;
  nextCard: () => void;
  previousCard: () => void;
  toggleAnswer: () => void;
  setShowAnswer: (show: boolean) => void;

  // Filter actions
  toggleDifficulty: (difficulty: Difficulty) => void;
  toggleSection: (section: string) => void;
  toggleTopic: (topic: string) => void;
  clearFilters: () => void;

  // Progress actions
  markCorrect: (questionId: string) => void;
  markIncorrect: (questionId: string) => void;
  resetProgress: () => void;
}

const freshProgress = (): UserProgress => ({
  questionsCompleted: new Set<string>(),
  questionsCorrect: new Set<string>(),
  questionsIncorrect: new Set<string>(),
  lastStudied: null,
  streak: 0,
});

const applyFilters = (
  questions: Question[],
  difficulties: Difficulty[],
  sections: string[],
  topics: string[]
): Question[] => {
  const filtered = questions.filter((q) => {
    const d = difficulties.length === 0 || difficulties.includes(q.difficulty);
    const s = sections.length === 0 || sections.includes(q.section);
    const t = topics.length === 0 || topics.includes(q.topic);
    return d && s && t;
  });
  return shuffleArray(filtered);
};

export const useStore = create<AppStore>()(
  persist(
    (set, get) => ({
      allQuestions: [],
      filteredQuestions: [],
      currentIndex: 0,
      showAnswer: false,
      activeStudentId: null,

      selectedDifficulties: [],
      selectedSections: [],
      selectedTopics: [],

      progress: freshProgress(),

      setQuestions: (questions) => {
        const { selectedDifficulties, selectedSections, selectedTopics } = get();
        set({
          allQuestions: questions,
          filteredQuestions: applyFilters(questions, selectedDifficulties, selectedSections, selectedTopics),
          currentIndex: 0,
        });
      },

      setActiveStudent: (studentId) => {
        const { allQuestions, selectedDifficulties, selectedSections, selectedTopics } = get();
        set({
          activeStudentId: studentId,
          filteredQuestions: applyFilters(allQuestions, selectedDifficulties, selectedSections, selectedTopics),
          currentIndex: 0,
          showAnswer: false,
          progress: freshProgress(),
        });
      },

      setCurrentIndex: (index) => set({ currentIndex: index, showAnswer: false }),

      nextCard: () => {
        const { filteredQuestions, currentIndex } = get();
        if (currentIndex < filteredQuestions.length - 1) {
          set({ currentIndex: currentIndex + 1, showAnswer: false });
        }
      },

      previousCard: () => {
        const { currentIndex } = get();
        if (currentIndex > 0) {
          set({ currentIndex: currentIndex - 1, showAnswer: false });
        }
      },

      toggleAnswer: () => set((state) => ({ showAnswer: !state.showAnswer })),
      setShowAnswer: (show) => set({ showAnswer: show }),

      toggleDifficulty: (difficulty) => {
        const { selectedDifficulties, allQuestions, selectedSections, selectedTopics } = get();
        const next = selectedDifficulties.includes(difficulty)
          ? selectedDifficulties.filter((d) => d !== difficulty)
          : [...selectedDifficulties, difficulty];
        set({
          selectedDifficulties: next,
          filteredQuestions: applyFilters(allQuestions, next, selectedSections, selectedTopics),
          currentIndex: 0,
          showAnswer: false,
        });
      },

      toggleSection: (section) => {
        const { selectedSections, allQuestions, selectedDifficulties, selectedTopics } = get();
        const next = selectedSections.includes(section)
          ? selectedSections.filter((s) => s !== section)
          : [...selectedSections, section];
        set({
          selectedSections: next,
          filteredQuestions: applyFilters(allQuestions, selectedDifficulties, next, selectedTopics),
          currentIndex: 0,
          showAnswer: false,
        });
      },

      toggleTopic: (topic) => {
        const { selectedTopics, allQuestions, selectedDifficulties, selectedSections } = get();
        const next = selectedTopics.includes(topic)
          ? selectedTopics.filter((t) => t !== topic)
          : [...selectedTopics, topic];
        set({
          selectedTopics: next,
          filteredQuestions: applyFilters(allQuestions, selectedDifficulties, selectedSections, next),
          currentIndex: 0,
          showAnswer: false,
        });
      },

      clearFilters: () => {
        const { allQuestions } = get();
        set({
          selectedDifficulties: [],
          selectedSections: [],
          selectedTopics: [],
          filteredQuestions: shuffleArray(allQuestions),
          currentIndex: 0,
          showAnswer: false,
        });
      },

      markCorrect: (questionId) => {
        set((state) => {
          const newCompleted = new Set(state.progress.questionsCompleted);
          const newCorrect = new Set(state.progress.questionsCorrect);
          const newIncorrect = new Set(state.progress.questionsIncorrect);
          newCompleted.add(questionId);
          newCorrect.add(questionId);
          newIncorrect.delete(questionId);
          return {
            progress: {
              ...state.progress,
              questionsCompleted: newCompleted,
              questionsCorrect: newCorrect,
              questionsIncorrect: newIncorrect,
              lastStudied: new Date(),
            },
          };
        });
      },

      markIncorrect: (questionId) => {
        set((state) => {
          const newCompleted = new Set(state.progress.questionsCompleted);
          const newIncorrect = new Set(state.progress.questionsIncorrect);
          newCompleted.add(questionId);
          newIncorrect.add(questionId);

          // Re-queue the wrong question at the end so the student sees it again
          const question = state.allQuestions.find((q) => q.id === questionId);
          const newFiltered = question
            ? [...state.filteredQuestions, question]
            : state.filteredQuestions;

          return {
            filteredQuestions: newFiltered,
            progress: {
              ...state.progress,
              questionsCompleted: newCompleted,
              questionsIncorrect: newIncorrect,
              lastStudied: new Date(),
            },
          };
        });
      },

      resetProgress: () => set({ progress: freshProgress() }),
    }),
    {
      name: 'studytok-storage',
      partialize: (state) => ({
        progress: state.progress,
        currentIndex: state.currentIndex,
        selectedDifficulties: state.selectedDifficulties,
        selectedSections: state.selectedSections,
        selectedTopics: state.selectedTopics,
        // activeStudentId intentionally not persisted — student picks themselves each session
      }),
      storage: {
        getItem: (name) => {
          const str = localStorage.getItem(name);
          if (!str) return null;
          const { state } = JSON.parse(str);
          return {
            state: {
              ...state,
              progress: {
                ...state.progress,
                questionsCompleted: new Set(state.progress?.questionsCompleted || []),
                questionsCorrect: new Set(state.progress?.questionsCorrect || []),
                questionsIncorrect: new Set(state.progress?.questionsIncorrect || []),
                lastStudied: state.progress?.lastStudied
                  ? new Date(state.progress.lastStudied)
                  : null,
              },
            },
          };
        },
        setItem: (name, value) => {
          const str = JSON.stringify({
            state: {
              ...value.state,
              progress: {
                ...value.state.progress,
                questionsCompleted: Array.from(value.state.progress.questionsCompleted),
                questionsCorrect: Array.from(value.state.progress.questionsCorrect),
                questionsIncorrect: Array.from(value.state.progress.questionsIncorrect),
              },
            },
          });
          localStorage.setItem(name, str);
        },
        removeItem: (name) => localStorage.removeItem(name),
      },
    }
  )
);
