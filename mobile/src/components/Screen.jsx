import { ScrollView, StyleSheet } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { colors, spacing } from "../constants/theme";

export default function Screen({
  children,
  style,
  contentContainerStyle,
  includeTopInset = true,
  includeBottomInset = true,
}) {
  const insets = useSafeAreaInsets();
  return (
    <ScrollView
      style={[styles.screen, style]}
      contentContainerStyle={[
        {
          paddingTop: spacing.medium + (includeTopInset ? insets.top : 0),
          paddingBottom: spacing.large + (includeBottomInset ? insets.bottom : 0),
          paddingLeft: spacing.medium + insets.left,
          paddingRight: spacing.medium + insets.right,
        },
        contentContainerStyle,
      ]}
      contentInsetAdjustmentBehavior="never"
      keyboardShouldPersistTaps="handled"
    >
      {children}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.background },
});
