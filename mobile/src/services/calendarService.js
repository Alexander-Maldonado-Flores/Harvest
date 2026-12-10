import { get } from "./api"; //this time we're only importing the get method

export function getCalendarEvents(startDate, endDate) { //get calander events from the backend based on user input
  return get(
    `/calendar?start_date=${encodeURIComponent(startDate)}` + //request sent to the backend and then the result gets sent to teh user
    `&end_date=${encodeURIComponent(endDate)}`
  );
}