import { Ionicons } from "@expo/vector-icons";
import { Pressable, StyleSheet, Text, View } from "react-native";
import Botanical from "./Botanical";
import GoalProgress from "./GoalProgress";
import { cardStyle, colors, spacing } from "../constants/theme";

export default function BucketCard({ bucket, open }) {
  const kind = bucket.type === "payoff" ? "Debt pruning tree" : "Savings plant";
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={bucket.name + ", " + kind + ", " + bucket.amountLabel + ", " + bucket.progress + "% progress"}
      onPress={open}
      style={({ pressed }) => [cardStyle, styles.card, pressed && styles.pressed]}
    >
      <View accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
        <Botanical type={bucket.type} progress={bucket.progress} size={52} />
      </View>
      <View style={styles.copy} accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
        <Text style={styles.name}>{bucket.name}</Text>
        <Text style={styles.note}>{kind}</Text>
        <GoalProgress bucket={bucket} />
      </View>
      <Ionicons name="chevron-forward" size={18} color={colors.muted} />
    </Pressable>
  );
}

const styles = StyleSheet.create({
  card: { flexDirection: "row", alignItems: "center", gap: spacing.small, padding: spacing.medium },
  pressed: { backgroundColor: colors.greenPale },
  copy: { flex: 1, gap: 4 },
  name: { color: colors.ink, fontSize: 17, fontWeight: "700" },
  note: { color: colors.muted },
});
