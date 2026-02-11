import CalendarPicker from "./CalendarPicker";
import TimeSlots from "./TimeSlots";
import PhoneInput from "./PhoneInput";

export default function RightPanel({
  step,
  setStep,
  name,
  phone,
  setName,
  setPhone,
  countryCode,
  setCountryCode,
  date,
  onDateSelect,
  selectedTime,
  onTimeSelect,
  loadingSlots,
  slots,
  error,
  onConfirm,
  confirming,
  onCancel,
  rescheduleMode,       
  setRescheduleMode,     
  booking       ,
  bookingStatus         
}) {

  return (
    <div className="text-white">

      {/* STEP 1: SELECT DATE & TIME */}
      {step === "select" && (
        <>
          <h2 className="text-xl font-semibold mb-4">
            Select a Date & Time
          </h2>

          <CalendarPicker
            selectedDate={date}
            onDateSelect={onDateSelect}
          />

          <div className="mt-6">
            <TimeSlots
              slots={slots}
              loading={loadingSlots}
              selectedTime={selectedTime}
              onTimeSelect={onTimeSelect}
            />
          </div>

          {selectedTime && (
            <button
              onClick={() => setStep("details")}
              className="mt-6 w-full bg-blue-600 py-2 rounded-lg"
            >
              Next →
            </button>
          )}
        </>
      )}

      {/* STEP 2: ENTER DETAILS */}
      {step === "details" && (
        <>
          <h2 className="text-xl font-semibold mb-4">
            Enter your details
          </h2>

          <input
            value={name}
            onChange={e => setName(e.target.value)}
            className="w-full mb-3 p-2 rounded bg-gray-800"
            placeholder="Name"
          />

          <PhoneInput
            phone={phone}
            setPhone={setPhone}
            countryCode={countryCode}
            setCountryCode={setCountryCode}
            
          />


          {error && (
            <div className="text-red-400 text-sm mb-3">
              {error}
            </div>
          )}

          <div className="flex justify-between">
            <button
              onClick={() => setStep("select")}
              className="text-gray-400"
            >
              ← Back
            </button>

          {step === "details" && (
            
          <>
   
            {rescheduleMode && booking && (
                      <div className="mb-3 text-sm text-yellow-400">
                      <p className="text-yellow-400 text-sm">
                        You are rescheduling from{" "}
                        <strong>{booking.date} at {booking.time}</strong>
                      </p>
                      </div>
                    )}

          <button
            onClick={() => onConfirm(rescheduleMode)}
            disabled={confirming}
            className={`px-6 py-2 rounded-lg flex items-center justify-center gap-2
              ${confirming
                ? "bg-zinc-600 cursor-not-allowed"
                : "bg-blue-600 hover:bg-blue-700"}
            `}
          >
              {confirming && (
                  <span className="w-4 h-4 border-2 border-white/40 border-t-white rounded-full animate-spin"></span>
                )}

                {confirming
                  ? "Please wait..."
                  : rescheduleMode
                    ? "Confirm Reschedule"
                    : "Confirm Booking"}
            {/* {rescheduleMode ? "Confirm Reschedule" : "Confirm Booking"} */}
          </button>

                        {/* 🚫 NO RESCHEDULE BUTTON HERE */}
            </>
          )}
          {step === "confirm" && booking && (
          <div className="flex gap-3 justify-center">
            <button
              onClick={() => {
                setRescheduleMode(true);
                setStep("select");
              }}
              className="px-4 py-2 bg-zinc-700 rounded-lg"
            >
              Reschedule
            </button>

            <button
              onClick={onCancel}
              className="px-4 py-2 bg-red-600 rounded-lg"
            >
              Cancel
            </button>
          </div>
        )}




          </div>
        </>
      )}

      {/* STEP 3: CONFIRMATION */}
      {step === "confirm" && (
        <div className="text-center space-y-4">
          <div className="text-green-500 text-3xl">✅</div>

        <h2 className="text-xl font-semibold">
          {bookingStatus === "rescheduled"
            ? "Booking Rescheduled"
            : "Booking Confirmed"}
        </h2>


          <div className="flex justify-center gap-4">
            <button
              onClick={() => setStep("select")}
              className="px-4 py-2 bg-zinc-700 rounded-lg"
            >
              New Booking
            </button>

            <button
              onClick={onCancel}
              className="px-4 py-2 bg-red-600 rounded-lg"
            >
              Cancel
            </button>
            <button
              onClick={() => {
                setStep("select");
                setRescheduleMode(true);
              }}
              className="px-4 py-2 bg-zinc-700 rounded-lg"
            >
              Reschedule
            </button>

          </div>
        </div>
      )}
    </div>
  );
}

