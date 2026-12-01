// Harvest Goal Creation Form

import { useRef, useState } from "react";
import { StyleSheet, Text } from "react-native";

import Sheet from "./Sheet";
import { Button, Field } from "./Form";
import { createGoal } from "../services/goalService";
import { colors, spacing } from "../constants/theme";

export default function GoalCreationSheet({
  bucket,
  close,
  save,
}) {
  const [name, setName] = useState(bucket.name);
  const [amount, setAmount] = useState("");
  const [targetDate, setTargetDate] = useState("");
  const [error, setError] = useState(null);
  const [saving, setSaving] = useState(false);

  const submitting = useRef(false);

  async function submit() {
    if (submitting.current) return;

    const trimmedName = name.trim();
    const trimmedAmount = amount.trim();
    const trimmedDate = targetDate.trim();

    if (!trimmedName) {
      setError("Enter a goal name.");
      return;
    }

    if (
      !/^\d{1,9}(?:\.\d{1,2})?$/.test(trimmedAmount)
    ) {
      setError("Enter a valid savings target.");
      return;
    }

    const [whole, fraction = ""] =
      trimmedAmount.split(".");

    const targetCents =
      Number(whole) * 100 +
      Number(fraction.padEnd(2, "0"));

    if (
      !Number.isSafeInteger(targetCents) ||
      targetCents <= 0
    ) {
      setError("Savings target must be positive.");
      return;
    }

    if (
      trimmedDate &&
      !/^\d{4}-\d{2}-\d{2}$/.test(trimmedDate)
    ) {
      setError("Use YYYY-MM-DD for the target date.");
      return;
    }

    submitting.current = true;
    setSaving(true);
    setError(null);

    let goal;

    try {
      goal = await createGoal({
        name: trimmedName,
        target_amount_cents: targetCents,
        bucket_id: bucket.backendId,
        target_date: trimmedDate || null,
      });
    } catch (err) {
      setError(
        (err.message || "Unable to create goal.") +
        " Check existing goals before retrying."
      );
      return;
    } finally {
      submitting.current = false;
      setSaving(false);
    }

    save(goal);
  }

  function handleClose() {
    if (!submitting.current) {
      close();
    }
  }

  return (
    <Sheet
      title="Create financial goal"
      close={handleClose}
    >
      <Text style={styles.note}>
        Set a savings target for {bucket.name}.
      </Text>

      <Field
        label="Goal name"
        value={name}
        onChangeText={setName}
        maxLength={60}
      />

      <Field
        label="Savings target (USD)"
        value={amount}
        onChangeText={setAmount}
        keyboardType="decimal-pad"
        maxLength={12}
      />

      <Field
        label="Target date (optional)"
        value={targetDate}
        onChangeText={setTargetDate}
        placeholder="YYYY-MM-DD"
        maxLength={10}
      />

      {error && (
        <Text
          accessibilityRole="alert"
          style={styles.error}
        >
          {error}
        </Text>
      )}

      <Button
        title={
          saving
            ? "Creating goal..."
            : "Create goal"
        }
        onPress={submit}
      />
    </Sheet>
  );
}

const styles = StyleSheet.create({
  note: {
    color: colors.muted,
    marginBottom: spacing.medium,
  },

  error: {
    color: "#A12626",
    marginBottom: spacing.small,
  },
});