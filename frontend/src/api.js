const BASE_URL = "http://localhost:8000";

export async function getAvailability(date) {
  const res = await fetch(`${BASE_URL}/availability?date=${date}`);
  return res.json();
}

export async function sendMessage(payload) {
  const res = await fetch("http://localhost:8000/message", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || "Request failed");
  }

  return res.json();
}



// ===============================
// CANCEL BOOKING
// ===============================
export async function cancelBooking(payload) {
  const res = await fetch(`${BASE_URL}/cancel`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  return res.json();
}

// ===============================
// RESCHEDULE BOOKING
// ===============================
export async function rescheduleBooking(payload) {
  const res = await fetch(`${BASE_URL}/reschedule`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  return res.json();
}
