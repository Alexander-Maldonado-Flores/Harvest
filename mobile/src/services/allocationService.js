import { get, post } from "./api";

export const getAllocations = () =>
  get("/allocations");

export const createAllocation = (data) =>
  post("/allocations", data);