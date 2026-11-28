import { Ionicons } from "@expo/vector-icons";
import { Tabs } from "expo-router";
import { colors } from "../../constants/theme";

function tabOptions(title, icon) {
  return {
    title,
    tabBarAccessibilityLabel: title,
    tabBarIcon: ({ focused, color, size }) => (
      <Ionicons name={focused ? icon : icon + "-outline"} color={color} size={size} />
    ),
  };
}

export default function TabsLayout() {
  return (
    <Tabs
      initialRouteName="dashboard"
      backBehavior="initialRoute"
      screenOptions={{
        headerStyle: { backgroundColor: colors.paper },
        headerTintColor: colors.ink,
        tabBarActiveTintColor: colors.greenDark,
        tabBarInactiveTintColor: colors.muted,
        tabBarActiveBackgroundColor: colors.greenPale,
        tabBarStyle: { backgroundColor: colors.paper, borderTopColor: colors.line },
        tabBarLabelStyle: { fontWeight: "600" },
      }}
    >
      <Tabs.Screen name="dashboard" options={{ ...tabOptions("Home", "home"), headerShown: false }} />
      <Tabs.Screen name="buckets" options={tabOptions("Buckets", "leaf")} />
      <Tabs.Screen name="calendar" options={tabOptions("Calendar", "calendar")} />
      <Tabs.Screen name="projections" options={tabOptions("Forecast", "stats-chart")} />
    </Tabs>
  );
}
