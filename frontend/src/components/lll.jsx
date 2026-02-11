import { useState } from "react";
import LeftPanel from "./LeftPanel";
import RightPanel from "./RightPanel";
import {
  getAvailability,
  sendMessage,
  cancelBooking
} from "../api";
import { rescheduleBooking } from "../api";

export default function BookingPanel() {
  // -------------------------------
  // CORE BOOKING STATE
  // -------------------------------
  const [date, setDate] = useState("");
  const [slots, setSlots] = useState([]);
  const [selectedTime, setSelectedTime] = useState("");

  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");

  const [step, setStep] = useState("select"); 
  // select | details | confirm

  const [loadingSlots, setLoadingSlots] = useState(false);
  const [error, setError] = useState(null);

  const [booking, setBooking] = useState(null); // backend response
  const [rescheduleMode, setRescheduleMode] = useState(false);
  const [bookingStatus, setBookingStatus] = useState(null); // "confirmed" | "rescheduled"
  const [rescheduleInfo, setRescheduleInfo] = useState(null);


  // -------------------------------
  // DATE SELECT → AUTO LOAD SLOTS
  // -------------------------------
  async function onDateSelect(d) {
    setDate(d);
    setSelectedTime("");
    setSlots([]);
    setError(null);

    setLoadingSlots(true);
    try {
      const res = await getAvailability(d);
      setSlots(res.available_slots || []);
    } catch (e) {
      setError("Failed to load availability");
    } finally {
      setLoadingSlots(false);
    }
  }

  // -------------------------------
  // CONFIRM BOOKING (ONLY PLACE)
  // -------------------------------
async function confirmBooking(isReschedule = false) {
  setError(null);

  // 🛑 safety check
  if (isReschedule && !booking) {
    setError("No booking to reschedule");
    return;
  }

  try {
    const res = isReschedule
      ? await rescheduleBooking({
          name,
          phone,
          old_date: booking.date,
          old_time: booking.time,
          booked_at: booking.booked_at,
          new_date: date,
          new_time: selectedTime
        })
      : await sendMessage({
          action: "confirm",
          date,
          time: selectedTime,
          name,
          phone
        });

    if (res.success === false || res.status === "error") {
      setError(res.message || "Booking failed");
      return;
    }

    // ✅ CONFIRMED
    if (!isReschedule) {
      setBooking(res.booking);
      setBookingStatus("confirmed");
    }

    // 🔁 RESCHEDULED
    if (res.status === "rescheduled") {
      setBooking({
        ...booking,
        date: res.booking.date,
        time: res.booking.time,
        booked_at: new Date().toISOString()
      });
      setBookingStatus("rescheduled");
    }

    setRescheduleMode(false);
    setStep("confirm");

  } catch (err) {
    console.error(err);
    setError("Server error while booking");
  }
}



  // -------------------------------
  // CANCEL
  // -------------------------------
  async function handleCancel() {
    if (!booking) return;

    await cancelBooking({
      name: booking.name,
      phone: booking.phone,
      date: booking.date,
      time: booking.time,
      booked_at: booking.booked_at
    });

    // Reset
    setBooking(null);
    setDate("");
    setSelectedTime("");
    setName("");
    setPhone("");
    setSlots([]);
    setStep("select");
  }

  return (
    <div className="min-h-screen bg-zinc-900 text-white flex items-center justify-center">
      <div className="w-full max-w-6xl bg-zinc-800 rounded-2xl shadow-lg grid grid-cols-3 overflow-hidden">

        {/* LEFT PANEL */}
        <div className="p-6 border-r border-zinc-700">
        <LeftPanel
          step={step}
          booking={booking}
          date={date}
          time={selectedTime}
          rescheduleInfo={rescheduleInfo}
        />

        </div>

        {/* RIGHT PANEL */}
        <div className="col-span-2 p-6">
        <RightPanel
          step={step}
          setStep={setStep}

          date={date}
          onDateSelect={onDateSelect}

          slots={slots}
          loadingSlots={loadingSlots}
          selectedTime={selectedTime}
          onTimeSelect={setSelectedTime}

          name={name}
          phone={phone}
          setName={setName}
          setPhone={setPhone}

          error={error}

          onConfirm={confirmBooking}
          onCancel={handleCancel}

          rescheduleMode={rescheduleMode}
          setRescheduleMode={setRescheduleMode}
          booking={booking}
          bookingStatus={bookingStatus}
        />


        </div>

      </div>
    </div>
  );
}
