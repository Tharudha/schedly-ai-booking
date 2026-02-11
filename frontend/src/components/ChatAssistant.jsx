export default function ChatAssistant({ step, booking }) {
  // STEP: SELECT / DETAILS
  if (step !== "confirm" || !booking) {
    return (
      <div className="text-sm text-zinc-400">
        Please select a date and time to continue.
      </div>
    );
  }

  // CONFIRMED / RESCHEDULED
  const isRescheduled = booking.status === "rescheduled";

  return (
    <div className="space-y-3">
      <div className="text-green-400 font-semibold text-lg">
        {isRescheduled ? "Appointment Rescheduled 🎉" : "Appointment Confirmed 🎉"}
      </div>

      {isRescheduled && booking.oldDate && (
        <div className="text-sm text-zinc-300">
          <p className="line-through">
            {booking.oldDate} at {booking.oldTime}
          </p>
        </div>
      )}

      <div className="text-sm text-zinc-200">
        📅 <strong>{booking.date}</strong><br />
        ⏰ <strong>{booking.time}</strong>
      </div>

      <div className="text-sm text-zinc-400 pt-2">
        Thank you for booking with <strong>Schedly</strong>.
      </div>
    </div>
  );
}
