import { useState } from "react";
import LeftPanel from "./LeftPanel";
import RightPanel from "./RightPanel";
import {
  getAvailability,
  sendMessage,
  cancelBooking,
  rescheduleBooking
} from "../api";

export default function BookingPanel() {
  const [date, setDate] = useState("");
  const [slots, setSlots] = useState([]);
  const [selectedTime, setSelectedTime] = useState("");

  const [name, setName] = useState("");

  const [step, setStep] = useState("select"); // select | details | confirm
  const [loadingSlots, setLoadingSlots] = useState(false);
  const [error, setError] = useState(null);

  const [booking, setBooking] = useState(null);
  const [rescheduleMode, setRescheduleMode] = useState(false);
  const [bookingStatus, setBookingStatus] = useState(null);

  const [confirming, setConfirming] = useState(false);
  const [countryCode, setCountryCode] = useState("+94");
  const [phone, setPhone] = useState("");

  const fullPhone = `${countryCode}${phone}`;


  async function onDateSelect(d) {
    setDate(d);
    setSelectedTime("");
    setSlots([]);
    setError(null);

    setLoadingSlots(true);
    try {
      const res = await getAvailability(d);
      setSlots(res.available_slots || []);
    } finally {
      setLoadingSlots(false);
    }
  }

  async function confirmBooking(isReschedule = false) {
    if (confirming) return; // 🔒 prevent double click
    setConfirming(true);
    setError(null);

    try {
      const res = isReschedule
        ? await rescheduleBooking({
            name,
            phone: fullPhone,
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
            phone: fullPhone
          });

      if (res.status === "error" || res.success === false) {
        setError(res.message || "Booking failed");
        setConfirming(false);
        return;
      }

      setBooking(res.booking);
      setBookingStatus(res.status || "confirmed");
      setRescheduleMode(false);
      setStep("confirm");
    } catch (e) {
    } finally {
        setConfirming(false); // ✅ always reset
    }
  }

  async function handleCancel() {
    if (!booking) return;

    await cancelBooking({
      name: booking.name,
      phone: booking.fullPhone,
      date: booking.date,
      time: booking.time,
      booked_at: booking.booked_at
    });

    setBooking(null);
    setDate("");
    setSelectedTime("");
    setName("");
    setPhone("");
    setSlots([]);
    setStep("select");
  }

  return (
    <div className="min-h-screen bg-zinc-900 flex items-center justify-center p-6">
      {/* WHITE PREMIUM FRAME */}
      <div className="bg-white rounded-3xl p-[2px] shadow-2xl w-full max-w-7xl">
        {/* DARK APP */}
        <div className="bg-zinc-800 rounded-3xl grid grid-cols-3 overflow-hidden text-white">

          {/* LEFT PANEL */}
          <div className="p-8 border-r border-white/10">
            <LeftPanel
              date={date}
              time={selectedTime}
              step={step}
              booking={booking}
            />
          </div>

          {/* RIGHT PANEL */}
          <div className="col-span-2 p-8">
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
              countryCode={setCountryCode}
              setCountryCode={setCountryCode} 

              error={error}
              confirming={confirming}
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
    </div>
  );
}
