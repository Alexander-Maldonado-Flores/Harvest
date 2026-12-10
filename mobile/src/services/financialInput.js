//this is input validation for financial inputs
export function parseCents(value) {
  const input = value.trim();
//this validates monetary input format
  if (!/^\d{1,9}(?:\.\d{1,2})?$/.test(input)) {
    throw new Error("Enter a valid dollar amount.");
  }

  const [whole, fraction = ""] = input.split(".");
//this converts to sents
  const cents =
    Number(whole) * 100 +
    Number(fraction.padEnd(2, "0"));
//checks if the computed cents is postitive
  if (!Number.isSafeInteger(cents) || cents <= 0) {
    throw new Error("Amount must be positive.");
  }

  return cents;
}
//this gets the current date
export function localToday() {
  const now = new Date();

  return [
    now.getFullYear(),
    String(now.getMonth() + 1).padStart(2, "0"),
    String(now.getDate()).padStart(2, "0"),
  ].join("-");
}

//this is the input validation for date inputs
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