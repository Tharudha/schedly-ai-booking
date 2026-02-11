import ChatAssistant from "./ChatAssistant";
import logo from "../assets/schedly-logo.png"; // adjust path if needed

export default function LeftPanel({ date, time, step, booking }) {
  return (
    <div className="space-y-8">

      {/* BRAND */}
      <div className="space-y-3">
        <img
          src={logo}
          alt="Schedly"
          className="w-52 h-auto drop-shadow-lg"
        />

        <p className="text-xs tracking-widest text-zinc-400">
          SMART SCHEDULING
        </p>
      </div>

      {/* MEETING INFO */}
      <div>
        <p className="text-2xl font-semibold">
          30 Minute Meeting
        </p>

        <div className="text-sm text-zinc-300 space-y-1 mt-2">
          <p>⏱ 30 min</p>
          <p>🌍 Asia / Colombo</p>
        </div>
      </div>

      {/* CHAT / STATUS */}
      <ChatAssistant
        date={date}
        time={time}
        step={step}
        booking={booking}
      />
    </div>
  );
}
