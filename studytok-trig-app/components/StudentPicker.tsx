'use client';

import { useRef, useState } from 'react';
import { ChevronRight, Users, Delete } from 'lucide-react';
import { useClassStore } from '@/lib/classStore';
import { AnimatePresence, motion } from 'framer-motion';

const TEACHER_PIN = '0723';
const LONG_PRESS_MS = 700;

interface StudentPickerProps {
  onSelectStudent: (studentId: string) => void;
  onTeacherMode: () => void;
}

export default function StudentPicker({ onSelectStudent, onTeacherMode }: StudentPickerProps) {
  const { students, stats } = useClassStore();
  const [showPin, setShowPin] = useState(false);
  const [pin, setPin] = useState('');
  const [shake, setShake] = useState(false);
  const longPressTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  // ── Long-press handlers ────────────────────────────────────────────────
  const startPress = () => {
    longPressTimer.current = setTimeout(() => {
      setShowPin(true);
      setPin('');
    }, LONG_PRESS_MS);
  };

  const cancelPress = () => {
    if (longPressTimer.current) {
      clearTimeout(longPressTimer.current);
      longPressTimer.current = null;
    }
  };

  // ── PIN logic ──────────────────────────────────────────────────────────
  const handleDigit = (d: string) => {
    if (pin.length >= 4) return;
    const next = pin + d;
    setPin(next);
    if (next.length === 4) {
      if (next === TEACHER_PIN) {
        setShowPin(false);
        setPin('');
        onTeacherMode();
      } else {
        setShake(true);
        setTimeout(() => {
          setShake(false);
          setPin('');
        }, 600);
      }
    }
  };

  const handleBackspace = () => setPin((p) => p.slice(0, -1));

  const closePin = () => {
    setShowPin(false);
    setPin('');
  };

  return (
    <div className="h-full flex flex-col bg-gray-50 dark:bg-gray-900">
      {/* Header — long-press the title to open PIN */}
      <div className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 px-6 py-5">
        <div className="flex items-center gap-3">
          <Users className="w-8 h-8 text-primary-500 flex-shrink-0" />
          <div
            onMouseDown={startPress}
            onMouseUp={cancelPress}
            onMouseLeave={cancelPress}
            onTouchStart={startPress}
            onTouchEnd={cancelPress}
            onTouchCancel={cancelPress}
            className="select-none cursor-default"
          >
            <h1 className="text-xl font-bold text-gray-900 dark:text-white leading-tight">
              Precalculus 3: Trigonometry
            </h1>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Tap your name to begin
            </p>
          </div>
        </div>
      </div>

      {/* Student list */}
      <div className="flex-1 overflow-y-auto p-4">
        {students.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center px-6">
            <Users className="w-16 h-16 text-gray-300 dark:text-gray-600 mb-4" />
            <h2 className="text-lg font-semibold text-gray-700 dark:text-gray-300 mb-2">
              No students yet
            </h2>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Ask your teacher to set up the class roster.
            </p>
          </div>
        ) : (
          <div className="space-y-2 max-w-lg mx-auto">
            {[...students]
              .sort((a, b) => a.lastName.localeCompare(b.lastName) || a.firstName.localeCompare(b.firstName))
              .map((student) => {
                const s = stats[student.id];
                const attempts = s?.totalAttempts ?? 0;
                const pct = attempts > 0 ? Math.round((s.totalCorrect / attempts) * 100) : null;

                return (
                  <button
                    key={student.id}
                    onClick={() => onSelectStudent(student.id)}
                    className="w-full flex items-center gap-3 p-4 bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 hover:border-primary-400 hover:shadow-md transition-all text-left"
                  >
                    <div className="w-10 h-10 rounded-full bg-primary-500/20 flex items-center justify-center text-primary-700 dark:text-primary-300 font-bold text-sm flex-shrink-0">
                      {student.firstName[0]}{student.lastName[0]}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="font-semibold text-gray-900 dark:text-white truncate">
                        {student.firstName} {student.lastName}
                      </p>
                      {attempts > 0 ? (
                        <p className="text-xs text-gray-500 dark:text-gray-400">
                          {attempts} attempted · {pct}% correct
                        </p>
                      ) : (
                        <p className="text-xs text-gray-400 dark:text-gray-500">No attempts yet</p>
                      )}
                    </div>
                    <ChevronRight className="w-5 h-5 text-gray-300 dark:text-gray-600 flex-shrink-0" />
                  </button>
                );
              })}
          </div>
        )}
      </div>

      {/* PIN modal */}
      <AnimatePresence>
        {showPin && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={closePin}
              className="fixed inset-0 bg-black/50 z-40"
            />
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.9 }}
              transition={{ type: 'spring', damping: 20, stiffness: 300 }}
              className="fixed inset-0 z-50 flex items-center justify-center p-6"
            >
              <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl p-6 w-full max-w-xs">
                <h2 className="text-lg font-bold text-center text-gray-900 dark:text-white mb-1">
                  Teacher Access
                </h2>
                <p className="text-sm text-center text-gray-500 dark:text-gray-400 mb-6">
                  Enter PIN to continue
                </p>

                {/* Dots */}
                <motion.div
                  animate={shake ? { x: [-8, 8, -6, 6, -4, 4, 0] } : {}}
                  transition={{ duration: 0.4 }}
                  className="flex justify-center gap-4 mb-6"
                >
                  {[0, 1, 2, 3].map((i) => (
                    <div
                      key={i}
                      className={`w-4 h-4 rounded-full border-2 transition-colors ${
                        i < pin.length
                          ? shake
                            ? 'bg-red-500 border-red-500'
                            : 'bg-primary-500 border-primary-500'
                          : 'border-gray-300 dark:border-gray-600'
                      }`}
                    />
                  ))}
                </motion.div>

                {/* Keypad */}
                <div className="grid grid-cols-3 gap-3">
                  {['1','2','3','4','5','6','7','8','9'].map((d) => (
                    <button
                      key={d}
                      onClick={() => handleDigit(d)}
                      className="h-14 rounded-xl bg-gray-100 dark:bg-gray-700 text-xl font-semibold text-gray-900 dark:text-white hover:bg-gray-200 dark:hover:bg-gray-600 active:scale-95 transition-all"
                    >
                      {d}
                    </button>
                  ))}
                  {/* Bottom row: blank, 0, backspace */}
                  <div />
                  <button
                    onClick={() => handleDigit('0')}
                    className="h-14 rounded-xl bg-gray-100 dark:bg-gray-700 text-xl font-semibold text-gray-900 dark:text-white hover:bg-gray-200 dark:hover:bg-gray-600 active:scale-95 transition-all"
                  >
                    0
                  </button>
                  <button
                    onClick={handleBackspace}
                    className="h-14 rounded-xl bg-gray-100 dark:bg-gray-700 flex items-center justify-center hover:bg-gray-200 dark:hover:bg-gray-600 active:scale-95 transition-all"
                  >
                    <Delete className="w-5 h-5 text-gray-600 dark:text-gray-400" />
                  </button>
                </div>
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </div>
  );
}
