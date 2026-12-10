// Harvest Goal Service

//import get and psot methods
import { get, post } from "./api";

export function getGoals() { //get the goals from the backend
  return get("/goals");
}

export function createGoal({ //create a new goal based on user input
  name,
  target_amount_cents,
  bucket_id = null,
  target_date = null,
}) {
  if (typeof name !== "string" || !name.trim()) {
    throw new Error("Goal name is required."); //if name is missing or invalid throw an error
  }

  if (
    !Number.isSafeInteger(target_amount_cents) || //input validation
    target_amount_cents <= 0
  ) {
    throw new Error("Goal amount must be positive.");
  }

  return post("/goals", { //send the created goal data to the backend
    name: name.trim(),
    target_amount_cents,
    bucket_id,
    target_date,
  });
}