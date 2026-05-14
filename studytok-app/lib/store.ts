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
  shuffleMode: boolean;

  // Filters
  selectedDifficulties: Difficulty[];
  selectedSections: string[];
  selectedTopics: string[];

  // Progress
  progress: UserProgress;

  // Actions
  setQuestions: (questions: Question[]) => void;
  setCurrentIndex: (index: number) => void;
  nextCard: () => void;
  previousCard: () => void;
  toggleAnswer: () => void;
  setShowAnswer: (show: boolean) => void;
  toggleShuffleMode: () => void;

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

const filterQuestions = (
  questions: Question[],
  difficulties: Difficulty[],
  sections: string[],
  topics: string[],
  shuffle: boolean
): Question[] => {
  const filtered = questions.filter(q => {
    const difficultyMatch = difficulties.length === 0 || difficulties.includes(q.difficulty);
    const sectionMatch = sections.length === 0 || sections.includes(q.section);
    const topicMatch = topics.length === 0 || topics.includes(q.topic);
    return difficultyMatch && sectionMatch && topicMatch;
  });

  return shuffle ? shuffleArray(filtered) : filtered;
};

export const useStore = create<AppStore>()(
  persist(
    (set, get) => ({
      // Initial state
      allQuestions: [],
      filteredQuestions: [],
      currentIndex: 0,
      showAnswer: false,
      shuffleMode: false,

      selectedDifficulties: [],
      selectedSections: [],
      selectedTopics: [],

      progress: {
        questionsCompleted: new Set<string>(),
        questionsCorrect: new Set<string>(),
        questionsIncorrect: new Set<string>(),
        lastStudied: null,
        streak: 0,
      },

      // Actions
      setQuestions: (questions) => {
        const { shuffleMode } = get();
        const processed = shuffleMode ? shuffleArray(questions) : questions;
        set({
          allQuestions: questions,
          filteredQuestions: processed,
          currentIndex: 0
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

      toggleShuffleMode: () => {
        const { shuffleMode, allQuestions, selectedDifficulties, selectedSections, selectedTopics } = get();
        const newShuffleMode = !shuffleMode;
        const filtered = filterQuestions(allQuestions, selectedDifficulties, selectedSections, selectedTopics, newShuffleMode);
        set({
          shuffleMode: newShuffleMode,
          filteredQuestions: filtered,
          currentIndex: 0,
          showAnswer: false
        });
      },

      // Filter actions
      toggleDifficulty: (difficulty) => {
        const { selectedDifficulties, allQuestions, selectedSections, selectedTopics, shuffleMode } = get();
        const newDifficulties = selectedDifficulties.includes(difficulty)
          ? selectedDifficulties.filter(d => d !== difficulty)
          : [...selectedDifficulties, difficulty];

        const filtered = filterQuestions(allQuestions, newDifficulties, selectedSections, selectedTopics, shuffleMode);
        set({
          selectedDifficulties: newDifficulties,
          filteredQuestions: filtered,
          currentIndex: 0,
          showAnswer: false
        });
      },

      toggleSection: (section) => {
        const { selectedSections, allQuestions, selectedDifficulties, selectedTopics, shuffleMode } = get();
        const newSections = selectedSections.includes(section)
          ? selectedSections.filter(s => s !== section)
          : [...selectedSections, section];

        const filtered = filterQuestions(allQuestions, selectedDifficulties, newSections, selectedTopics, shuffleMode);
        set({
          selectedSections: newSections,
          filteredQuestions: filtered,
          currentIndex: 0,
          showAnswer: false
        });
      },

      toggleTopic: (topic) => {
        const { selectedTopics, allQuestions, selectedDifficulties, selectedSections, shuffleMode } = get();
        const newTopics = selectedTopics.includes(topic)
          ? selectedTopics.filter(t => t !== topic)
          : [...selectedTopics, topic];

        const filtered = filterQuestions(allQuestions, selectedDifficulties, selectedSections, newTopics, shuffleMode);
        set({
          selectedTopics: newTopics,
          filteredQuestions: filtered,
          currentIndex: 0,
          showAnswer: false
        });
      },

      clearFilters: () => {
        const { allQuestions, shuffleMode } = get();
        const filtered = shuffleMode ? shuffleArray(allQuestions) : allQuestions;
        set({
          selectedDifficulties: [],
          selectedSections: [],
          selectedTopics: [],
          filteredQuestions: filtered,
          currentIndex: 0,
          showAnswer: false
        });
      },

      // Progress actions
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
            }
          };
        });
      },

      markIncorrect: (questionId) => {
        set((state) => {
          const newCompleted = new Set(state.progress.questionsCompleted);
          const newIncorrect = new Set(state.progress.questionsIncorrect);

          newCompleted.add(questionId);
          newIncorrect.add(questionId);

          return {
            progress: {
              ...state.progress,
              questionsCompleted: newCompleted,
              questionsIncorrect: newIncorrect,
              lastStudied: new Date(),
            }
          };
        });
      },

      resetProgress: () => {
        set({
          progress: {
            questionsCompleted: new Set<string>(),
            questionsCorrect: new Set<string>(),
            questionsIncorrect: new Set<string>(),
            lastStudied: null,
            streak: 0,
          }
        });
      },
    }),
    {
      name: 'studytok-storage',
      partialize: (state) => ({
        progress: state.progress,
        currentIndex: state.currentIndex,
        selectedDifficulties: state.selectedDifficulties,
        selectedSections: state.selectedSections,
        selectedTopics: state.selectedTopics,
        shuffleMode: state.shuffleMode,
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
                lastStudied: state.progress?.lastStudied ? new Date(state.progress.lastStudied) : null,
              }
            }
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
              }
            }
          });
          localStorage.setItem(name, str);
        },
        removeItem: (name) => localStorage.removeItem(name),
      }
    }
  )
);
