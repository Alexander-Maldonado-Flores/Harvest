// Dated, fixed UI fixtures. These examples do not run a financial model.
export const forecastMonths = [
  { short: "Nov", date: "November 30, 2026" },
  { short: "Dec", date: "December 31, 2026" },
  { short: "Jan", date: "January 31, 2027" },
  { short: "Feb", date: "February 28, 2027" },
  { short: "Mar", date: "March 31, 2027" },
  { short: "Apr", date: "April 30, 2027" },
];

export const forecastScenarios = [
  {
    id: "harvest-demo",
    name: "Harvest sample",
    action: "Use My Harvest Data",
    description: "Preview an example using Harvest’s sample balance.",
    values: [2480, 2660, 2840, 3020, 3200, 3380],
  },
  {
    id: "fresh-demo",
    name: "Start Fresh sample",
    action: "Start Fresh",
    description: "Open an independent example with its own sample starting balance.",
    values: [1000, 1270, 1540, 1810, 2080, 2350],
  },
];

const dollars = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

export const formatPreviewBalance = (value) => dollars.format(value);
