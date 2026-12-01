// Harvest Goal Service

import { get, post } from "./api";

export function getGoals() {
  return get("/goals");
}

export function createGoal({
  name,
  target_amount_cents,
  bucket_id = null,
  target_date = null,
}) {
  if (typeof name !== "string" || !name.trim()) {
    throw new Error("Goal name is required.");
  }

  if (
    !Number.isSafeInteger(target_amount_cents) ||
    target_amount_cents <= 0
  ) {
    throw new Error("Goal amount must be positive.");
  }

  return post("/goals", {
    name: name.trim(),
    target_amount_cents,
    bucket_id,
    target_date,
  });
}