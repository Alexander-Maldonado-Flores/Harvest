

import { useState } from "react";
import { useRouter } from "expo-router";
import { StyleSheet, Text, View } from "react-native";
import BucketCard from "../../components/BucketCard";
import BucketPreviewSheet from "../../components/BucketPreviewSheet";
import { Button } from "../../components/Form";
import Screen from "../../components/Screen";
import { gardenPreview } from "../../constants/gardenPreview";
import { cardStyle, colors, spacing } from "../../constants/theme";
import { useBucketPreview } from "../../state/BucketPreviewProvider";

export default function Buckets() {
  const router = useRouter();
  const { buckets, create } = useBucketPreview();
  const [creating, setCreating] = useState(false);
  return (
    <Screen
      includeTopInset={false}
      includeBottomInset={false}
      contentContainerStyle={styles.content}
    >
      <Text accessibilityRole="header" style={styles.heading}>Your garden</Text>
      <Text style={styles.note}>Demo data · Bucket changes last for this session.</Text>
      <Button title="Create bucket" onPress={() => setCreating(true)} />
      <Text style={styles.note}>Sample totals from the original demo</Text>
      <View style={styles.summary}>
        <View style={[cardStyle, styles.summaryCard]}>
          <Text style={styles.note}>Saved toward goals</Text>
          <Text style={styles.amount}>{gardenPreview.savedTowardGoals}</Text>
        </View>
        <View style={[cardStyle, styles.summaryCard]}>
          <Text style={styles.note}>Remaining payoff</Text>
          <Text style={styles.amount}>{gardenPreview.remainingPayoff}</Text>
        </View>
      </View>

      <Text accessibilityRole="header" style={styles.heading}>Goal progress</Text>
      {buckets.length === 0
        ? <Text style={styles.note}>Your garden is empty. Create a savings or debt payoff bucket to get started.</Text>
        : buckets.map((bucket) => (
          <BucketCard
            key={bucket.id}
            bucket={bucket}
            open={() => router.push({ pathname: "/bucket/[id]", params: { id: bucket.id } })}
          />
        ))}
      {creating && (
        <BucketPreviewSheet close={() => setCreating(false)} save={(values) => {
          create(values);
          setCreating(false);
        }} />
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: { gap: spacing.medium },
  heading: { color: colors.ink, fontSize: 22, fontWeight: "700" },
  note: { color: colors.muted },
  summary: { flexDirection: "row", flexWrap: "wrap", gap: spacing.small },
  summaryCard: { flexBasis: 135, flexGrow: 1, padding: spacing.medium, gap: spacing.small },
  amount: { color: colors.greenDark, fontSize: 23, fontWeight: "800" },
});
