import { get, post } from "./api"; //I basically just imported the get and psot functions from the api.js

export const getAccounts = () => get("/accounts"); // get accounts from the backend
export const createAccount = (account) => post("/accounts", account); //create new accounts
export function calculateTrackedFunds(accounts) { //this adds all teh balances in the account together to get the total
  return accounts.reduce((sum, account) => sum + (account.balance_cents || 0), 0);
}
export function formatCents(cents) { //alex wanted have it as cents
  return (cents / 100).toLocaleString("en-US", { style: "currency", currency: "USD" });//but then we converted it to dollar amounts by dividing it by 10
}