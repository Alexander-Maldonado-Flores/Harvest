import { useMemo, useState } from "react";
import { useRouter } from "expo-router";
import { StyleSheet, Text, View } from "react-native";

import BucketCard from "../../components/BucketCard";
import BucketPreviewSheet from "../../components/BucketPreviewSheet";
import { Button } from "../../components/Form";
import Screen from "../../components/Screen";

import {
  cardStyle,
  colors,
  spacing,
} from "../../constants/theme";

import {
  useBucketPreview,
} from "../../state/BucketPreviewProvider";

import {
  buildGardenBuckets,
  calculateGardenTotal,
  formatGardenCents,
} from "../../services/gardenService";

export default function Buckets() {
  const router = useRouter();

  const [creating, setCreating] = useState(false);
  const [notice, setNotice] = useState(null);

  const {
    buckets,
    goals,
    loading,
    error,
    refresh,
  } = useBucketPreview();

  const garden = useMemo(() => {
    try {
      return {
        buckets: buildGardenBuckets(buckets, goals),
        total: calculateGardenTotal(buckets),
        error: null,
      };
    } catch (err) {
      return {
        buckets: [],
        total: null,
        error: err.message,
      };
    }
  }, [buckets, goals]);

  const visibleError = error || garden.error;

  async function handleBucketCreated(bucket) {
    setCreating(false);

    setNotice(
      `${bucket.name} was created successfully.`
    );

    const refreshed = await refresh();

    if (!refreshed) {
      setNotice(
        "Bucket created. Refresh the garden to view it."
      );
    }
  }

  function openCreationForm() {
    setNotice(null);
    setCreating(true);
  }

  return (
    <Screen
      includeTopInset={false}
      includeBottomInset={false}
      contentContainerStyle={styles.content}
    >
      <Text
        accessibilityRole="header"
        style={styles.heading}
      >
        Your garden
      </Text>

      {!loading && !visibleError && (
        <Button
          title="Create bucket"
          onPress={openCreationForm}
        />
      )}

      <Button
        title="Refresh garden"
        kind="secondary"
        onPress={refresh}
      />

      {notice && (
        <Text
          accessibilityLiveRegion="polite"
          style={styles.notice}
        >
          {notice}
        </Text>
      )}

      {loading ? (
        <Text style={styles.note}>
          Loading your garden...
        </Text>
      ) : visibleError ? (
        <View style={[cardStyle, styles.summaryCard]}>
          <Text style={styles.heading}>
            Garden unavailable
          </Text>

          <Text style={styles.note}>
            {visibleError}
          </Text>

          <Button
            title="Try again"
            onPress={refresh}
          />
        </View>
      ) : (
        <>
          <Text style={styles.note}>
            Connected financial records
          </Text>

          <View style={styles.summary}>
            <View style={[cardStyle, styles.summaryCard]}>
              <Text style={styles.note}>
                Total allocated savings
              </Text>

              <Text style={styles.amount}>
                {formatGardenCents(garden.total)}
              </Text>
            </View>

            <View style={[cardStyle, styles.summaryCard]}>
              <Text style={styles.note}>
                Savings buckets
              </Text>

              <Text style={styles.amount}>
                {garden.buckets.length}
              </Text>
            </View>
          </View>

          <Text
            accessibilityRole="header"
            style={styles.heading}
          >
            Goal progress
          </Text>

          {garden.buckets.length === 0 ? (
            <Text style={styles.note}>
              Your garden is empty.
              Create a savings bucket to get started.
            </Text>
          ) : (
            garden.buckets.map((bucket) => (
              <BucketCard
                key={bucket.id}
                bucket={bucket}
                open={() =>
                  router.push({
                    pathname: "/bucket/[id]",
                    params: { id: bucket.id },
                  })
                }
              />
            ))
          )}
        </>
      )}

      {creating && (
        <BucketPreviewSheet
          close={() => setCreating(false)}
          save={handleBucketCreated}
        />
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: {
    gap: spacing.medium,
  },

  heading: {
    color: colors.ink,
    fontSize: 22,
    fontWeight: "700",
  },

  note: {
    color: colors.muted,
  },

  notice: {
    color: colors.greenDark,
    fontWeight: "600",
  },

  summary: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: spacing.small,
  },

  summaryCard: {
    flexBasis: 135,
    flexGrow: 1,
    padding: spacing.medium,
    gap: spacing.small,
  },

  amount: {
    color: colors.greenDark,
    fontSize: 23,
    fontWeight: "800",
  },
});