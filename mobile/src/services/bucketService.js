// Harvest API Service
// Harvest Bucket Service

import { get, post } from "./api";

export function getBuckets() {
  return get("/buckets");
}

export function createBucket(name) {
  if (typeof name !== "string" || !name.trim()) {
    throw new Error("Bucket name is required.");
  }

  return post("/buckets", {
    name: name.trim(),
  });
}