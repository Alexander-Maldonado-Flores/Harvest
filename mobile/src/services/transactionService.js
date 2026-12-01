import { get, post } from "./api";

export const getTransactions = () =>
  get("/transactions");

export const createTransaction = (data) =>
  post("/transactions", data);