import { StyleSheet, Text, View } from "react-native";
import ProgressBar from "./ProgressBar";
import { colors } from "../constants/theme";

// Progress and amounts are supplied by the preview or an authoritative response.
export default function GoalProgress({ bucket }) {
  return (
    <View style={styles.group}>
      <Text style={styles.amount}>{bucket.amountLabel}</Text>
      <ProgressBar value={bucket.progress} type={bucket.type} label={bucket.name + " progress"} />
    </View>
  );
}

const styles = StyleSheet.create({
  group: { gap: 8 },
  amount: { color: colors.muted },
});
