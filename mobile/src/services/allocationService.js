import { get, post } from "./api"; //same thing here i just imported those methods
/*basically we just get acllocations that are currently available on the backend
 and submit new ones*/
export const getAllocations = () =>
  get("/allocations");

export const createAllocation = (data) =>
  post("/allocations", data);