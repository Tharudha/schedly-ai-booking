export default function PhoneInput({
  phone,
  setPhone,
  countryCode,
  setCountryCode
}) {
  const safeCountryCode = typeof countryCode === "string" ? countryCode : "+94";

  return (
    <div className="flex gap-2">
      <select
        value={safeCountryCode}
        onChange={(e) => setCountryCode(e.target.value)}
        className="bg-zinc-800 rounded px-2"
      >
        <option value="+94">LK +94</option>
        <option value="+91">IN +91</option>
        <option value="+1">US +1</option>
        <option value="+44">UK +44</option>
      </select>

      <input
        type="tel"
        value={phone}
        onChange={(e) => setPhone(e.target.value)}
        className="flex-1 bg-zinc-800 rounded px-3"
        placeholder="Phone number"
      />
    </div>
  );
}
