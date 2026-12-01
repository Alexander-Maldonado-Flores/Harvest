import { useMemo, useState } from "react";

import {
  Stack,
  useLocalSearchParams,
  useRouter,
} from "expo-router";

import {
  StyleSheet,
  Text,
  View,
} from "react-native";

import Botanical from "../../components/Botanical";
import { Button } from "../../components/Form";
import GoalProgress from "../../components/GoalProgress";
import GoalCreationSheet from "../../components/GoalCreationSheet";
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
  formatGardenCents,
} from "../../services/gardenService";

export default function BucketDetail() {
  const router = useRouter();
  const { id } = useLocalSearchParams();

  const [creating, setCreating] = useState(false);
  const [notice, setNotice] = useState(null);

  const {
    buckets,
    goals,
    loading,
    error,
    refresh,
  } = useBucketPreview();

  const result = useMemo(() => {
    try {
      const entries = buildGardenBuckets(
        buckets,
        goals
      );

      return {
        bucket: entries.find(
          (entry) => entry.id === String(id)
        ),
        error: null,
      };
    } catch (err) {
      return {
        bucket: null,
        error: err.message,
      };
    }
  }, [buckets, goals, id]);

  const bucket = result.bucket;
  const visibleError = error || result.error;

  function returnToBuckets() {
    router.dismissTo("/(tabs)/buckets");
  }

  function openGoalForm() {
    setNotice(null);
    setCreating(true);
  }

  async function handleGoalCreated(goal) {
    setCreating(false);

    setNotice(
      `${goal.name} was created successfully.`
    );

    const refreshed = await refresh();

    if (!refreshed) {
      setNotice(
        "Goal created. Refresh to view it."
      );
    }
  }

  return (
    <Screen
      includeTopInset={false}
      contentContainerStyle={styles.content}
    >
      <Stack.Screen
        options={{ title: "Bucket details" }}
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
          Loading bucket...
        </Text>
      ) : visibleError ? (
        <>
          <Text style={styles.heading}>
            Bucket unavailable
          </Text>

          <Text style={styles.note}>
            {visibleError}
          </Text>

          <Button
            title="Try again"
            onPress={refresh}
          />
        </>
      ) : bucket ? (
        <>
          <Text style={styles.note}>
            Connected financial records
          </Text>

          <View style={[cardStyle, styles.card]}>
            <Text
              accessibilityRole="header"
              style={styles.heading}
            >
              {bucket.name}
            </Text>

            <View
              accessibilityElementsHidden
              importantForAccessibility="no-hide-descendants"
            >
              <Botanical
                type="savings"
                progress={bucket.progress}
                size={108}
              />
            </View>

            <Text style={styles.note}>
              Savings bucket
            </Text>

            <Text style={styles.amount}>
              {formatGardenCents(
                bucket.allocatedAmountCents
              )}
            </Text>

            <Text style={styles.note}>
              Total allocated savings
            </Text>
          </View>

          <View style={[cardStyle, styles.card]}>
            <Text
              accessibilityRole="header"
              style={styles.heading}
            >
              Financial goals
            </Text>

            {bucket.goals.length === 0 ? (
              <Text style={styles.note}>
                No financial goals linked yet.
              </Text>
            ) : (
              bucket.goals.map((goal) => (
                <View
                  key={goal.id}
                  style={styles.goal}
                >
                  <Text style={styles.goalName}>
                    {goal.name}
                  </Text>

                  <GoalProgress
                    bucket={{
                      name: goal.name,
                      type: "savings",
                      progress: Math.min(
                        100,
                        Math.max(
                          0,
                          Number(
                            goal.progress_percentage
                          )
                        )
                      ),
                      amountLabel:
                        formatGardenCents(
                          goal.allocated_amount_cents
                        ) +
                        " saved of " +
                        formatGardenCents(
                          goal.target_amount_cents
                        ),
                    }}
                  />

                  <Text style={styles.note}>
                    Remaining:{" "}
                    {formatGardenCents(
                      goal.remaining_amount_cents
                    )}
                  </Text>

                  {goal.target_date && (
                    <Text style={styles.note}>
                      Target date: {goal.target_date}
                    </Text>
                  )}

                  <Text style={styles.goalName}>
                    {goal.is_completed
                      ? "Goal achieved"
                      : "In progress"}
                  </Text>
                </View>
              ))
            )}
          </View>

          <Button
            title="Create financial goal"
            onPress={openGoalForm}
          />

          <Button
            title="Refresh bucket"
            kind="secondary"
            onPress={refresh}
          />
        </>
      ) : (
        <>
          <Text style={styles.heading}>
            Bucket unavailable
          </Text>

          <Text style={styles.note}>
            This bucket could not be found.
          </Text>
        </>
      )}

      <Button
        title="Back to Garden"
        kind="secondary"
        onPress={returnToBuckets}
      />

      {creating && bucket && (
        <GoalCreationSheet
          bucket={bucket}
          close={() => setCreating(false)}
          save={handleGoalCreated}
        />
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: {
    gap: spacing.medium,
  },

  card: {
    padding: spacing.medium,
    gap: spacing.small,
  },

  heading: {
    color: colors.ink,
    fontSize: 20,
    fontWeight: "800",
  },

  note: {
    color: colors.muted,
  },

  notice: {
    color: colors.greenDark,
    fontWeight: "600",
  },

  amount: {
    color: colors.greenDark,
    fontSize: 28,
    fontWeight: "800",
  },

  goal: {
    gap: spacing.small,
    paddingVertical: spacing.small,
  },

  goalName: {
    color: colors.ink,
    fontWeight: "700",
  },
});