import type { Question, QuestionBank } from './types';

export function cn(...classes: (string | undefined | null | false)[]): string {
  return classes.filter(Boolean).join(' ');
}

export function parseClozeText(clozeText: string | undefined): {
  before: string;
  answer: string;
  after: string;
} {
  // Handle undefined or null input
  if (!clozeText) {
    return {
      before: '',
      answer: 'Error: No cloze text provided',
      after: ''
    };
  }

  // Match {{c1::answer}} pattern
  const match = clozeText.match(/^(.*?)\{\{c1::([^}]+)\}\}(.*)$/);

  if (match) {
    return {
      before: match[1],
      answer: match[2],
      after: match[3]
    };
  }

  // Fallback if pattern doesn't match
  return {
    before: clozeText,
    answer: '',
    after: ''
  };
}

export function shuffleArray<T>(array: T[]): T[] {
  const shuffled = [...array];
  for (let i = shuffled.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
  }
  return shuffled;
}

export function getUniqueValues<T>(array: T[], key: keyof T): string[] {
  const values = new Set<string>();
  array.forEach(item => {
    const value = item[key];
    if (typeof value === 'string') {
      values.add(value);
    }
  });
  return Array.from(values).sort();
}

export function getDifficultyColor(difficulty: string): string {
  switch (difficulty) {
    case 'easy':
      return 'bg-green-500/20 text-green-700 dark:text-green-300';
    case 'medium':
      return 'bg-yellow-500/20 text-yellow-700 dark:text-yellow-300';
    case 'hard':
      return 'bg-red-500/20 text-red-700 dark:text-red-300';
    default:
      return 'bg-gray-500/20 text-gray-700 dark:text-gray-300';
  }
}

export function formatDate(date: Date | null): string {
  if (!date) return 'Never';
  const now = new Date();
  const diff = now.getTime() - date.getTime();
  const minutes = Math.floor(diff / 60000);
  const hours = Math.floor(diff / 3600000);
  const days = Math.floor(diff / 86400000);

  if (minutes < 1) return 'Just now';
  if (minutes < 60) return `${minutes}m ago`;
  if (hours < 24) return `${hours}h ago`;
  return `${days}d ago`;
}

export async function loadQuestions(): Promise<Question[]> {
  try {
    const response = await fetch('/questions_mobile.json');
    const data: QuestionBank = await response.json();

    // Flatten all questions from groups
    const allQuestions: Question[] = [];
    data.groups.forEach(group => {
      allQuestions.push(...group.questions);
    });

    return allQuestions;
  } catch (error) {
    console.error('Failed to load questions:', error);
    return [];
  }
}
