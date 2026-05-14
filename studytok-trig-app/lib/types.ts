export type Difficulty = 'easy' | 'medium' | 'hard';

export type QuestionType = 'multiple_choice' | 'fill_in_blank';

export interface MCQuestion {
  id: string;
  type: 'multiple_choice';
  question: string;
  options: {
    A: string;
    B: string;
    C: string;
    D: string;
  };
  correct_answer: 'A' | 'B' | 'C' | 'D';
  difficulty: Difficulty;
  explanation: string;
  topic: string;
  section: string;
  lesson: string;
}

export interface ClozeQuestion {
  id: string;
  type: 'fill_in_blank';
  cloze_text: string;
  answer: string;
  difficulty: Difficulty;
  topic: string;
  section: string;
  lesson: string;
}

export type Question = MCQuestion | ClozeQuestion;

export interface QuestionGroup {
  group_name: string;
  question_count: number;
  questions: Question[];
}

export interface QuestionBank {
  version: string;
  generated_at: string;
  total_questions: number;
  group_by: string;
  groups: QuestionGroup[];
  metadata?: {
    question_types: Record<string, number>;
    difficulty_distribution: Record<string, number>;
    sections: string[];
  };
}

export interface UserProgress {
  questionsCompleted: Set<string>;
  questionsCorrect: Set<string>;
  questionsIncorrect: Set<string>;
  lastStudied: Date | null;
  streak: number;
}

export interface AppState {
  questions: Question[];
  currentIndex: number;
  filters: {
    difficulty: Difficulty[];
    sections: string[];
    topics: string[];
  };
  progress: UserProgress;
  showAnswer: boolean;
}

export interface Student {
  id: string;
  firstName: string;
  lastName: string;
}

export interface StudentStats {
  studentId: string;
  totalAttempts: number;
  totalCorrect: number;
  correctIds: string[];
  incorrectIds: string[];  // currently wrong, not yet re-answered correctly
  lastStudied: string | null;
}
