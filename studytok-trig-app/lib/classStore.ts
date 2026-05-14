'use client';

import { create } from 'zustand';
import {
  ref,
  onValue,
  set as fbSet,
  remove as fbRemove,
} from 'firebase/database';
import { db } from './firebase';
import type { Student, StudentStats } from './types';

const emptyStats = (studentId: string): StudentStats => ({
  studentId,
  totalAttempts: 0,
  totalCorrect: 0,
  correctIds: [],
  incorrectIds: [],
  lastStudied: null,
});

// Firebase stores objects, not arrays — convert back to arrays on read
function normalizeStats(raw: Record<string, unknown>): StudentStats {
  return {
    studentId: raw.studentId as string,
    totalAttempts: (raw.totalAttempts as number) ?? 0,
    totalCorrect: (raw.totalCorrect as number) ?? 0,
    correctIds: raw.correctIds ? Object.keys(raw.correctIds as object) : [],
    incorrectIds: raw.incorrectIds ? Object.keys(raw.incorrectIds as object) : [],
    lastStudied: (raw.lastStudied as string | null) ?? null,
  };
}

// Convert arrays to keyed objects for Firebase storage
function toKeyedObj(ids: string[]): Record<string, true> {
  const obj: Record<string, true> = {};
  ids.forEach((id) => { obj[id] = true; });
  return obj;
}

interface ClassStore {
  students: Student[];
  stats: Record<string, StudentStats>;
  initialized: boolean;

  addStudent: (firstName: string, lastName: string) => void;
  removeStudent: (id: string) => void;
  recordAttempt: (studentId: string, questionId: string, correct: boolean) => void;
  getSortedByAttempts: () => Array<{ student: Student; stats: StudentStats }>;
}

export const useClassStore = create<ClassStore>()((set, get) => ({
  students: [],
  stats: {},
  initialized: false,

  addStudent: (firstName, lastName) => {
    const id = `s_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`;
    const student: Student = { id, firstName, lastName };
    const stats = emptyStats(id);
    fbSet(ref(db, `students/${id}`), student);
    fbSet(ref(db, `stats/${id}`), {
      ...stats,
      correctIds: {},
      incorrectIds: {},
    });
  },

  removeStudent: (id) => {
    fbRemove(ref(db, `students/${id}`));
    fbRemove(ref(db, `stats/${id}`));
  },

  recordAttempt: (studentId, questionId, correct) => {
    const current = get().stats[studentId] || emptyStats(studentId);

    const newCorrectIds = correct
      ? Array.from(new Set([...current.correctIds, questionId]))
      : current.correctIds;

    const newIncorrectIds = correct
      ? current.incorrectIds.filter((id) => id !== questionId)
      : Array.from(new Set([...current.incorrectIds, questionId]));

    const updated: StudentStats = {
      studentId,
      totalAttempts: current.totalAttempts + 1,
      totalCorrect: current.totalCorrect + (correct ? 1 : 0),
      correctIds: newCorrectIds,
      incorrectIds: newIncorrectIds,
      lastStudied: new Date().toISOString(),
    };

    // Optimistic local update
    set((state) => ({ stats: { ...state.stats, [studentId]: updated } }));

    // Persist to Firebase
    fbSet(ref(db, `stats/${studentId}`), {
      ...updated,
      correctIds: toKeyedObj(newCorrectIds),
      incorrectIds: toKeyedObj(newIncorrectIds),
    });
  },

  getSortedByAttempts: () => {
    const { students, stats } = get();
    return [...students]
      .map((student) => ({
        student,
        stats: stats[student.id] || emptyStats(student.id),
      }))
      .sort((a, b) => b.stats.totalAttempts - a.stats.totalAttempts);
  },
}));

// Call once from the app to subscribe to Firebase and keep the store in sync
export function initFirebaseSync(): () => void {
  const unsubStudents = onValue(ref(db, 'students'), (snapshot) => {
    const val = snapshot.val();
    const students: Student[] = val ? Object.values(val) : [];
    useClassStore.setState({ students, initialized: true });
  });

  const unsubStats = onValue(ref(db, 'stats'), (snapshot) => {
    const val = snapshot.val() as Record<string, Record<string, unknown>> | null;
    const stats: Record<string, StudentStats> = {};
    if (val) {
      for (const [id, raw] of Object.entries(val)) {
        stats[id] = normalizeStats(raw);
      }
    }
    useClassStore.setState({ stats });
  });

  return () => {
    unsubStudents();
    unsubStats();
  };
}
