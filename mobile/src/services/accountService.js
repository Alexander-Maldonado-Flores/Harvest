import { get, post } from "./api";

export const getAccounts = () => get("/accounts");
export const createAccount = (account) => post("/accounts", account);
export function calculateTrackedFunds(accounts) {
  return accounts.reduce((sum, account) => sum + (account.balance_cents || 0), 0);
}
export function formatCents(cents) {
  return (cents / 100).toLocaleString("en-US", { style: "currency", currency: "USD" });
}