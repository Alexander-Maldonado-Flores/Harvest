export function parseCents(value) {
  const input = value.trim();

  if (!/^\d{1,9}(?:\.\d{1,2})?$/.test(input)) {
    throw new Error("Enter a valid dollar amount.");
  }

  const [whole, fraction = ""] = input.split(".");

  const cents =
    Number(whole) * 100 +
    Number(fraction.padEnd(2, "0"));

  if (!Number.isSafeInteger(cents) || cents <= 0) {
    throw new Error("Amount must be positive.");
  }

  return cents;
}

export function localToday() {
  const now = new Date();

  return [
    now.getFullYear(),
    String(now.getMonth() + 1).padStart(2, "0"),
    String(now.getDate()).padStart(2, "0"),
  ].join("-");
}

export function validateDate(value) {
  const input = value.trim();
  const parsed = new Date(input);

  if (
    !/^\d{4}-\d{2}-\d{2}$/.test(input) ||
    !Number.isFinite(parsed.getTime()) ||
    parsed.toISOString().slice(0, 10) !== input
  ) {
    throw new Error("Enter a valid date in YYYY-MM-DD format.");
  }

  return input;
}