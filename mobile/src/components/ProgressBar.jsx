import { StyleSheet, Text, View } from "react-native";
import { colors } from "../constants/theme";

export default function ProgressBar({ value, type, label }) {
  const progressLabel = label ?? (type === "payoff" ? "Payoff progress" : "Savings progress");
  if (!Number.isFinite(value)) {
    return <Text style={styles.label}>{progressLabel}: unavailable</Text>;
  }
  const fill = Math.max(0, Math.min(100, value));
  return (
    <View
      accessible
      accessibilityRole="progressbar"
      accessibilityLabel={progressLabel}
      accessibilityValue={{ text: String(value) + "%" }}
    >
      <View style={styles.track}>
        <View
          style={[
            styles.fill,
            { width: String(fill) + "%", backgroundColor: type === "payoff" ? colors.payoff : colors.green },
          ]}
        />
      </View>
      <Text style={styles.label}>{value}%</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  track: { height: 7, borderRadius: 99, backgroundColor: colors.track, overflow: "hidden" },
  fill: { height: "100%", borderRadius: 99 },
  label: { color: colors.ink, marginTop: 4 },
});
