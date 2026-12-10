// Harvest API Service
// Harvest Bucket Service

import { get, post } from "./api"; //import methods

export function getBuckets() { //get buckets that exist in the backend
  return get("/buckets");
}

export function createBucket(name) { //create a new bucket based on input from the user;
  if (typeof name !== "string" || !name.trim()) { //input validation
    throw new Error("Bucket name is required."); //error handeling
  }

  return post("/buckets", { //then sends the bucket data to the backend
    name: name.trim(),
  });
}