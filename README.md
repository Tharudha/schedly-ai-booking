# AI Appointment Booking System

An AI-assisted appointment booking backend with business rules, 
Google Calendar locking, and CRM logging.

## Features
- Natural language booking (text-based)
- Business rule enforcement
- Google Calendar as source of truth
- Prevents double booking
- Max bookings per user per day
- Cancellation & rescheduling
- Full lifecycle CRM logging (Google Sheets)

## Architecture
User → API → Rules Engine → Google Calendar  
                      ↘ CRM Logging (Sheets)

## Tech Stack
- FastAPI (Python)
- Google Calendar API
- Google Sheets API
- dateparser
- pytz

## API Endpoints

### POST /message
Book an appointment.

```json
{
  "name": "John",
  "text": "Book tomorrow at 3pm",
  "phone": "+94770000001"
}

# Schedly – AI Appointment Booking System

Schedly is a modern, Calendly-style appointment booking system with real-time availability, Google Calendar integration, and CRM logging.

Built as a full-stack SaaS-ready project.

---

## 🚀 Features

- 📅 Real-time slot availability (Google Calendar = source of truth)
- 🔁 Reschedule & Cancel bookings
- 🧠 Booking rules engine (working hours, cooldowns, limits)
- 🗂 CRM logging (Google Sheets – append-only logs)
- 🌍 Timezone-aware (Asia/Colombo)
- 📱 Country code phone input
- 🎨 Premium SaaS-style UI (React + Tailwind)
- 🔐 No in-memory booking state (calendar-driven)

---

## 🧱 Tech Stack

### Frontend
- React
- Tailwind CSS
- Vite

### Backend
- FastAPI
- Google Calendar API
- Google Sheets API
- gspread
- pytz

---

## 🧠 Architecture Principles

- Google Calendar is the **single source of truth**
- CRM logs are **append-only**
- No in-memory booking state
- Idempotent booking checks

---

## 📸 Screenshots

> (Add screenshots of your UI here)

---

## ⚙️ Setup (Local)

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
