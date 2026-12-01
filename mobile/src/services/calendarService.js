import { get } from "./api";

export function getCalendarEvents(startDate, endDate) {
  return get(
    `/calendar?start_date=${encodeURIComponent(startDate)}` +
    `&end_date=${encodeURIComponent(endDate)}`
  );
}