'use client';

import { ArrowLeft, BarChart2, Download } from 'lucide-react';
import { useClassStore } from '@/lib/classStore';

interface GradeReportProps {
  onBack: () => void;
}

export default function GradeReport({ onBack }: GradeReportProps) {
  const { students, stats } = useClassStore();

  const sortedStudents = [...students].sort(
    (a, b) => a.lastName.localeCompare(b.lastName) || a.firstName.localeCompare(b.firstName)
  );

  const exportCSV = () => {
    const rows = [
      ['Last Name', 'First Name', 'Attempted', 'Correct', 'Wrong', 'Accuracy'],
      ...sortedStudents.map((student) => {
        const s = stats[student.id];
        const attempted = s?.totalAttempts ?? 0;
        const correct = s?.totalCorrect ?? 0;
        const wrong = attempted - correct;
        const pct = attempted > 0 ? `${Math.round((correct / attempted) * 100)}%` : '—';
        return [student.lastName, student.firstName, attempted, correct, wrong, pct];
      }),
    ];
    const csv = rows.map((r) => r.map(String).join(',')).join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `grade_report_${new Date().toISOString().slice(0, 10)}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const accuracyColor = (pct: number | null) => {
    if (pct === null) return 'text-gray-400 dark:text-gray-500';
    if (pct >= 80) return 'text-green-600 dark:text-green-400';
    if (pct >= 60) return 'text-yellow-600 dark:text-yellow-400';
    return 'text-red-600 dark:text-red-400';
  };

  return (
    <div className="h-full flex flex-col bg-gray-50 dark:bg-gray-900">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <button
              onClick={onBack}
              className="p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
            >
              <ArrowLeft className="w-5 h-5 text-gray-600 dark:text-gray-400" />
            </button>
            <BarChart2 className="w-5 h-5 text-blue-500" />
            <h1 className="text-lg font-bold text-gray-900 dark:text-white">Grade Report</h1>
          </div>
          <button
            onClick={exportCSV}
            disabled={students.length === 0}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-blue-500 text-white text-sm font-medium hover:bg-blue-600 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
          >
            <Download className="w-4 h-4" />
            CSV
          </button>
        </div>
        <p className="text-xs text-gray-500 dark:text-gray-400 mt-1 ml-11">
          {students.length} student{students.length !== 1 ? 's' : ''} · sorted by last name
        </p>
      </div>

      {/* Table */}
      <div className="flex-1 overflow-y-auto">
        {students.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <BarChart2 className="w-14 h-14 text-gray-300 dark:text-gray-600 mb-3" />
            <p className="text-gray-500 dark:text-gray-400 text-sm">
              No students added yet.
            </p>
          </div>
        ) : (
          <div className="p-4 max-w-2xl mx-auto">
            {/* Column headers */}
            <div className="grid grid-cols-12 gap-1 px-3 py-2 text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide">
              <div className="col-span-4">Student</div>
              <div className="col-span-2 text-center">Attempted</div>
              <div className="col-span-2 text-center text-green-600 dark:text-green-400">Correct</div>
              <div className="col-span-2 text-center text-red-500 dark:text-red-400">Wrong</div>
              <div className="col-span-2 text-center">Accuracy</div>
            </div>

            <div className="space-y-1.5">
              {sortedStudents.map((student) => {
                const s = stats[student.id];
                const attempted = s?.totalAttempts ?? 0;
                const correct = s?.totalCorrect ?? 0;
                const wrong = attempted - correct;
                const pct = attempted > 0 ? Math.round((correct / attempted) * 100) : null;

                return (
                  <div
                    key={student.id}
                    className="grid grid-cols-12 gap-1 px-3 py-3 bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 items-center"
                  >
                    <div className="col-span-4 min-w-0">
                      <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
                        {student.lastName}, {student.firstName}
                      </p>
                    </div>
                    <div className="col-span-2 text-center text-sm font-semibold text-gray-700 dark:text-gray-300">
                      {attempted}
                    </div>
                    <div className="col-span-2 text-center text-sm font-semibold text-green-600 dark:text-green-400">
                      {correct}
                    </div>
                    <div className="col-span-2 text-center text-sm font-semibold text-red-500 dark:text-red-400">
                      {wrong}
                    </div>
                    <div className={`col-span-2 text-center text-sm font-bold ${accuracyColor(pct)}`}>
                      {pct !== null ? `${pct}%` : '—'}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
