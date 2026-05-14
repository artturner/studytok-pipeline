'use client';

import { useState, useRef } from 'react';
import { ArrowLeft, UserPlus, Trash2, Trophy, BarChart2, Upload } from 'lucide-react';
import { useClassStore } from '@/lib/classStore';

interface ClassManagerProps {
  onBack: () => void;
  onLeaderboard: () => void;
  onGradeReport: () => void;
}

export default function ClassManager({ onBack, onLeaderboard, onGradeReport }: ClassManagerProps) {
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [importStatus, setImportStatus] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const { students, stats, addStudent, removeStudent } = useClassStore();

  const handleCSVImport = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!fileInputRef.current) return;
    fileInputRef.current.value = '';
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      const text = event.target?.result as string;
      const lines = text.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);

      let added = 0;
      let skipped = 0;

      for (const line of lines) {
        // Support comma or tab delimiters
        const parts = line.split(/,|\t/).map((p) => p.trim().replace(/^["']|["']$/g, ''));
        if (parts.length < 2) { skipped++; continue; }

        const [a, b] = parts;
        // Skip header rows
        if (/^(first\s*name|firstname|first)$/i.test(a)) continue;

        if (a && b) {
          addStudent(a, b);
          added++;
        } else {
          skipped++;
        }
      }

      setImportStatus(
        skipped > 0
          ? `Imported ${added} student${added !== 1 ? 's' : ''} (${skipped} row${skipped !== 1 ? 's' : ''} skipped)`
          : `Imported ${added} student${added !== 1 ? 's' : ''}`
      );
      setTimeout(() => setImportStatus(null), 4000);
    };
    reader.readAsText(file);
  };

  const handleAdd = () => {
    const f = firstName.trim();
    const l = lastName.trim();
    if (f && l) {
      addStudent(f, l);
      setFirstName('');
      setLastName('');
    }
  };

  const sortedStudents = [...students].sort(
    (a, b) => a.lastName.localeCompare(b.lastName) || a.firstName.localeCompare(b.firstName)
  );

  return (
    <div className="h-full flex flex-col bg-gray-50 dark:bg-gray-900">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 p-4">
        <div className="flex items-center gap-2 mb-4">
          <button
            onClick={onBack}
            className="p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
          >
            <ArrowLeft className="w-5 h-5 text-gray-600 dark:text-gray-400" />
          </button>
          <h1 className="text-lg font-bold text-gray-900 dark:text-white">Teacher Mode</h1>
        </div>

        {/* Report buttons */}
        <div className="flex gap-2">
          <button
            onClick={onLeaderboard}
            className="flex-1 flex items-center justify-center gap-2 py-2 px-3 rounded-lg bg-yellow-50 dark:bg-yellow-900/20 text-yellow-700 dark:text-yellow-300 border border-yellow-200 dark:border-yellow-800 hover:bg-yellow-100 dark:hover:bg-yellow-900/40 transition-colors text-sm font-medium"
          >
            <Trophy className="w-4 h-4" />
            Leaderboard
          </button>
          <button
            onClick={onGradeReport}
            className="flex-1 flex items-center justify-center gap-2 py-2 px-3 rounded-lg bg-blue-50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 border border-blue-200 dark:border-blue-800 hover:bg-blue-100 dark:hover:bg-blue-900/40 transition-colors text-sm font-medium"
          >
            <BarChart2 className="w-4 h-4" />
            Grade Report
          </button>
        </div>
      </div>

      {/* Add student */}
      <div className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 p-4">
        <p className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider mb-3">
          Add Student
        </p>
        <div className="flex gap-2">
          <input
            type="text"
            placeholder="First name"
            value={firstName}
            onChange={(e) => setFirstName(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleAdd()}
            className="flex-1 min-w-0 px-3 py-2 rounded-lg border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-900 text-sm text-gray-900 dark:text-white placeholder-gray-400 focus:outline-none focus:border-primary-400 dark:focus:border-primary-500"
          />
          <input
            type="text"
            placeholder="Last name"
            value={lastName}
            onChange={(e) => setLastName(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleAdd()}
            className="flex-1 min-w-0 px-3 py-2 rounded-lg border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-900 text-sm text-gray-900 dark:text-white placeholder-gray-400 focus:outline-none focus:border-primary-400 dark:focus:border-primary-500"
          />
          <button
            onClick={handleAdd}
            disabled={!firstName.trim() || !lastName.trim()}
            className="flex items-center justify-center w-10 h-10 rounded-lg bg-primary-500 text-white hover:bg-primary-600 disabled:opacity-40 disabled:cursor-not-allowed transition-colors flex-shrink-0"
            title="Add student"
          >
            <UserPlus className="w-5 h-5" />
          </button>
        </div>

        {/* CSV import */}
        <div className="mt-3 flex items-center gap-3">
          <input
            ref={fileInputRef}
            type="file"
            accept=".csv,.tsv,.txt"
            onChange={handleCSVImport}
            className="hidden"
            id="csv-upload"
          />
          <label
            htmlFor="csv-upload"
            className="flex items-center gap-2 px-3 py-2 rounded-lg border border-dashed border-gray-300 dark:border-gray-600 text-sm text-gray-500 dark:text-gray-400 hover:border-primary-400 hover:text-primary-600 dark:hover:text-primary-400 cursor-pointer transition-colors"
          >
            <Upload className="w-4 h-4" />
            Import CSV
          </label>
          {importStatus && (
            <span className="text-xs text-green-600 dark:text-green-400 font-medium">
              {importStatus}
            </span>
          )}
          {!importStatus && (
            <span className="text-xs text-gray-400 dark:text-gray-500">
              FirstName, LastName — one per row
            </span>
          )}
        </div>
      </div>

      {/* Roster */}
      <div className="flex-1 overflow-y-auto p-4">
        {sortedStudents.length === 0 ? (
          <p className="text-center text-sm text-gray-400 dark:text-gray-500 mt-8">
            No students added yet
          </p>
        ) : (
          <div className="space-y-2 max-w-lg mx-auto">
            <p className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider px-1 mb-2">
              {sortedStudents.length} student{sortedStudents.length !== 1 ? 's' : ''}
            </p>
            {sortedStudents.map((student) => {
              const s = stats[student.id];
              const attempts = s?.totalAttempts ?? 0;
              const pct = attempts > 0 ? Math.round((s.totalCorrect / attempts) * 100) : null;

              return (
                <div
                  key={student.id}
                  className="flex items-center justify-between p-3 bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700"
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <div className="w-9 h-9 rounded-full bg-primary-500/20 flex items-center justify-center text-primary-700 dark:text-primary-300 font-bold text-xs flex-shrink-0">
                      {student.firstName[0]}{student.lastName[0]}
                    </div>
                    <div className="min-w-0">
                      <p className="font-medium text-gray-900 dark:text-white text-sm truncate">
                        {student.lastName}, {student.firstName}
                      </p>
                      <p className="text-xs text-gray-500 dark:text-gray-400">
                        {attempts > 0 ? `${attempts} attempted · ${pct}% correct` : 'No attempts'}
                      </p>
                    </div>
                  </div>
                  <button
                    onClick={() => removeStudent(student.id)}
                    className="p-2 text-gray-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg transition-colors flex-shrink-0 ml-2"
                    title="Remove student"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
