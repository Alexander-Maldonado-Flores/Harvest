import { useState } from "react";
import { Stack, useLocalSearchParams, useRouter } from "expo-router";
import { Alert, StyleSheet, Text, View } from "react-native";
import Botanical from "../../components/Botanical";
import BucketPreviewSheet from "../../components/BucketPreviewSheet";
import { Button } from "../../components/Form";
import GoalProgress from "../../components/GoalProgress";
import Screen from "../../components/Screen";
import { cardStyle, colors, spacing } from "../../constants/theme";
import { useBucketPreview } from "../../state/BucketPreviewProvider";

const sampleActivity = {
  emergency: { title: "Savings contribution", date: "Nov 24, 2026", amount: "$75.00" },
  travel: { title: "Savings contribution", date: "Nov 20, 2026", amount: "$30.00" },
  laptop: { title: "Principal payment", date: "Nov 18, 2026", amount: "$60.00" },
};
const demoPercentage = new Intl.NumberFormat("en-US", {
  style: "percent",
  signDisplay: "exceptZero",
  maximumFractionDigits: 2,
});

export default function BucketDetail() {
  const router = useRouter();
  const { id } = useLocalSearchParams();
  const { buckets, edit, remove } = useBucketPreview();
  const bucket = buckets.find((entry) => entry.id === id);
  const example = bucket && sampleActivity[bucket.id];
  const [editing, setEditing] = useState(false);

  function returnToBuckets() {
    router.dismissTo("/(tabs)/buckets");
  }

  function confirmRemove() {
    Alert.alert("Remove demo bucket?", "This only removes the bucket from this preview session.", [
      { text: "Keep bucket", style: "cancel" },
      { text: "Remove", style: "destructive", onPress: () => { remove(bucket.id); returnToBuckets(); } },
    ]);
  }

  return (
    <Screen includeTopInset={false} contentContainerStyle={styles.content}>
      <Stack.Screen options={{ title: "Bucket details" }} />
      {bucket ? (
        <>
          <Text style={styles.note}>Demo data · Current session only</Text>
          <View style={[cardStyle, styles.card]}>
            <Text accessibilityRole="header" style={styles.heading}>{bucket.name}</Text>
            <View accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
              <Botanical type={bucket.type} progress={bucket.progress} size={108} />
            </View>
            <Text style={styles.note}>{bucket.type === "payoff" ? "Debt payoff" : "Savings goal"}</Text>
            <GoalProgress bucket={bucket} />
            {bucket.previewApy ? (
              <Text style={styles.note}>Demo APY {demoPercentage.format(Number(bucket.previewApy) / 100)}</Text>
            ) : null}
          </View>
          <View style={[cardStyle, styles.card]}>
            <Text accessibilityRole="header" style={styles.heading}>Transaction activity</Text>
            {example ? (
              <>
                <Text style={styles.note}>Sample activity</Text>
                <View style={styles.activityRow}>
                  <View style={styles.activityCopy}>
                    <Text style={styles.activityName}>{example.title}</Text>
                    <Text style={styles.note}>{example.date}</Text>
                  </View>
                  <Text style={styles.activityName}>{example.amount}</Text>
                </View>
              </>
            ) : <Text style={styles.note}>No activity yet for this demo bucket.</Text>}
          </View>
          <Button title="Edit demo bucket" onPress={() => setEditing(true)} />
          <Button title="Remove demo bucket" kind="secondary" onPress={confirmRemove} />
          {editing && <BucketPreviewSheet bucket={bucket} close={() => setEditing(false)} save={(values) => {
            edit(bucket.id, values);
            setEditing(false);
          }} />}
        </>
      ) : (
        <>
          <Text accessibilityRole="header" style={styles.heading}>Bucket unavailable</Text>
          <Text style={styles.note}>This bucket may have been removed or belonged to an earlier demo session.</Text>
          <Button title="Back to Buckets" onPress={returnToBuckets} />
        </>
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: { gap: spacing.medium },
  card: { padding: spacing.medium, gap: spacing.small },
  heading: { color: colors.ink, fontSize: 20, fontWeight: "800" },
  note: { color: colors.muted },
  activityRow: { flexDirection: "row", alignItems: "center", gap: spacing.small },
  activityCopy: { flex: 1, gap: 4 },
  activityName: { color: colors.ink, fontWeight: "700" },
});
