import { Redirect } from "expo-router";
//this simply redirects users to the dashboard page when the open the app
export default function Index() {
  return <Redirect href="/(tabs)/dashboard" />;
}
