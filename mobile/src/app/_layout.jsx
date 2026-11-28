import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { BucketPreviewProvider } from "../state/BucketPreviewProvider";

export default function RootLayout() {
  return (
    <BucketPreviewProvider>
      <StatusBar style="dark" />
      <Stack>
        <Stack.Screen name="index" options={{ headerShown: false }} />
        <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
      </Stack>
    </BucketPreviewProvider>
  );
}
