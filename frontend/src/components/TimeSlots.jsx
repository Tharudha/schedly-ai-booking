export default function TimeSlots({
  slots,
  loading,
  selectedTime,
  onTimeSelect
}) {
  if (loading) {
    return (
      <div className="text-gray-400 text-sm">
        Loading available times…
      </div>
    );
  }

  if (!slots || slots.length === 0) {
    return (
      <div className="text-gray-400 text-sm">
        No available time slots for this date.
      </div>
    );
  }

  return (
    <div className="grid grid-cols-3 gap-2">
      {slots.map(time => (
        <button
          key={time}
          onClick={() => onTimeSelect(time)}
          className={`py-2 rounded ${
            time === selectedTime
              ? "bg-green-600 text-white"
              : "bg-zinc-700"
          }`}
        >
          {time}
        </button>
      ))}
    </div>
  );
}
