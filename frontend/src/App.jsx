import BookingPanel from "./components/BookingPanel";

export default function App() {
  return (
    <div>
      <h2>AI Appointment Booking</h2>
      <BookingPanel />

    <button onClick={() => window.open("https://your-vapi-link")}>
        🎙️ Book with Voice
    </button>
     </div>

  );
}
