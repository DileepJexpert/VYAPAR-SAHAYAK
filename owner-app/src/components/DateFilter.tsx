import { useState } from 'react';
import { startOfWeek, startOfMonth, endOfDay, startOfDay } from 'date-fns';

type Preset = 'today' | 'week' | 'month' | 'custom';

interface DateFilterProps {
  onChange: (from: Date, to: Date) => void;
}

const PILLS: { key: Preset; label: string }[] = [
  { key: 'today', label: 'Aaj' },
  { key: 'week', label: 'Is Hafte' },
  { key: 'month', label: 'Is Mahine' },
  { key: 'custom', label: 'Custom' },
];

function toInputVal(d: Date) {
  return d.toISOString().slice(0, 10);
}

export default function DateFilter({ onChange }: DateFilterProps) {
  const [active, setActive] = useState<Preset>('today');
  const [customFrom, setCustomFrom] = useState(toInputVal(new Date()));
  const [customTo, setCustomTo] = useState(toInputVal(new Date()));

  function apply(preset: Preset) {
    setActive(preset);
    const now = new Date();
    if (preset === 'today') onChange(startOfDay(now), endOfDay(now));
    else if (preset === 'week') onChange(startOfWeek(now, { weekStartsOn: 1 }), endOfDay(now));
    else if (preset === 'month') onChange(startOfMonth(now), endOfDay(now));
  }

  return (
    <div>
      <div className="flex gap-2 overflow-x-auto pb-1">
        {PILLS.map(({ key, label }) => (
          <button
            key={key}
            onClick={() => key !== 'custom' ? apply(key) : setActive('custom')}
            className={`min-h-[44px] px-4 rounded-full text-sm font-medium whitespace-nowrap ${
              active === key ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-700'
            }`}
          >
            {label}
          </button>
        ))}
      </div>
      {active === 'custom' && (
        <div className="flex gap-2 mt-2 items-end">
          <input type="date" value={customFrom} onChange={(e) => setCustomFrom(e.target.value)}
            className="flex-1 h-11 rounded-lg border px-3 text-sm" />
          <input type="date" value={customTo} onChange={(e) => setCustomTo(e.target.value)}
            className="flex-1 h-11 rounded-lg border px-3 text-sm" />
          <button
            onClick={() => onChange(startOfDay(new Date(customFrom)), endOfDay(new Date(customTo)))}
            className="h-11 px-4 bg-primary-600 text-white rounded-lg text-sm font-medium min-w-[44px]"
          >
            Go
          </button>
        </div>
      )}
    </div>
  );
}
