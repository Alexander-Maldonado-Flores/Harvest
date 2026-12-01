import { get, post } from "./api";

export const getSchedules = () =>
  get("/schedules");

export const createSchedule = (data) =>
  post("/schedules", data);