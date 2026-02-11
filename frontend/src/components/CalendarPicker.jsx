import { useState } from "react";

export default function CalendarPicker({ selectedDate, onDateSelect }) {
  const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

  const [current, setCurrent] = useState(new Date());

  const year = current.getFullYear();
  const month = current.getMonth(); // 0-based

  const daysInMonth = new Date(year, month + 1, 0).getDate();

  const dates = Array.from({ length: daysInMonth }, (_, i) => {
    const day = String(i + 1).padStart(2, "0");
    const m = String(month + 1).padStart(2, "0");
    return `${year}-${m}-${day}`;
  });

  return (
    <div>
      {/* Header */}
      <div className="flex justify-between items-center mb-3">
        <button
          onClick={() =>
            setCurrent(new Date(year, month - 1, 1))
          }
        >
          ←
        </button>

        <div className="font-semibold">
          {current.toLocaleString("default", { month: "long" })} {year}
        </div>

        <button
          onClick={() =>
            setCurrent(new Date(year, month + 1, 1))
          }
        >
          →
        </button>
      </div>

      {/* Weekdays */}
      <div className="grid grid-cols-7 text-sm text-gray-400 mb-2">
        {days.map(d => (
          <div key={d} className="text-center">{d}</div>
        ))}
      </div>

      {/* Dates */}
      <div className="grid grid-cols-7 gap-2">
        {dates.map(d => (
          <button
            key={d}
            onClick={() => onDateSelect(d)}
            className={`h-10 rounded-full ${
              selectedDate === d
                ? "bg-blue-600"
                : "bg-gray-700"
            }`}
          >
            {d.split("-")[2]}
          </button>
        ))}
      </div>
    </div>
  );
}

