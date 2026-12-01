import { useState, useRef } from "react";
import { StyleSheet, Text } from "react-native";

import Sheet from "./Sheet";
import { Button, Field } from "./Form";

import { createBucket } from "../services/bucketService";
import { colors, spacing } from "../constants/theme";

export default function BucketPreviewSheet({
  close,
  save,
}) {
  const [name, setName] = useState("");
  const [error, setError] = useState(null);
  const [saving, setSaving] = useState(false);

  const submitting = useRef(false);

  async function submit() {
    if (submitting.current) return;

    const trimmed = name.trim();

    if (!trimmed) {
      setError("Enter a bucket name.");
      return;
    }

    submitting.current = true;
    setSaving(true);
    setError(null);

    let bucket;

    try {
      bucket = await createBucket(trimmed);
    } catch (err) {
      setError(
        err.message || "Unable to confirm bucket creation. Refresh the garden before retrying."
      );

      return;
    } finally {
      submitting.current = false;
      setSaving(false);
    }

    save(bucket);
  }

  function handleClose() {
    if (!submitting.current) {
      close();
    }
  }

  return (
    <Sheet
      title="Create savings bucket"
      close={handleClose}
    >
      <Text style={styles.note}>
        Create a savings category and add a
        financial goal afterward.
      </Text>

      <Field
        label="Bucket name"
        value={name}
        onChangeText={setName}
        maxLength={60}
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
            ? "Creating bucket..."
            : "Create bucket"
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