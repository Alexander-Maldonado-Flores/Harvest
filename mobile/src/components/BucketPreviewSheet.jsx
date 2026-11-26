import { useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import Sheet from "./Sheet";
import { Button, Field } from "./Form";
import { colors, spacing, touchTarget } from "../constants/theme";

const types = [
  { value: "savings", label: "Savings" },
  { value: "payoff", label: "Debt payoff" },
];

export default function BucketPreviewSheet({ bucket, close, save }) {
  const [name, setName] = useState(bucket?.name ?? "");
  const [type, setType] = useState(bucket?.type ?? "savings");
  const [amount, setAmount] = useState(bucket?.previewAmount ?? "");
  const [apy, setApy] = useState(bucket?.previewApy ?? "");
  const [errors, setErrors] = useState({});
  const amountEditable = !bucket || bucket.previewAmount !== undefined;

  function submit() {
    const trimmed = name.trim();
    const previewAmount = amount.trim();
    const previewApy = apy.trim();
    const next = {};
    if (!trimmed) next.name = "Enter a bucket name.";
    if (amountEditable && (!/^\d{1,9}(?:\.\d{1,2})?$/.test(previewAmount) || Number(previewAmount) <= 0)) {
      next.amount = "Enter a positive amount with up to two decimal places.";
    }
    if (previewApy && (!/^[+-]?\d{1,3}(?:\.\d{1,2})?$/.test(previewApy) || Number(previewApy) < -100)) {
      next.apy = "Enter a signed percentage of −100 or higher, with up to two decimal places.";
    }
    setErrors(next);
    if (Object.keys(next).length === 0) save({ name: trimmed, type, previewAmount, previewApy });
  }

  return (
    <Sheet title={bucket ? "Edit bucket preview" : "Create bucket"} close={close}>
      <Text style={styles.note}>Demo only · Changes last until you reload Harvest.</Text>
      <Field label="Bucket name" value={name} onChangeText={setName} maxLength={60} error={errors.name} />
      {!bucket && (
        <View style={styles.typeField}>
          <Text style={styles.label}>Bucket type</Text>
          <View style={styles.options} accessibilityRole="radiogroup">
            {types.map(({ value, label }) => (
              <Pressable
                key={value}
                accessibilityRole="radio"
                accessibilityState={{ checked: type === value }}
                onPress={() => setType(value)}
                style={[styles.option, type === value && styles.selected]}
              >
                <Text style={styles.label}>{label}</Text>
              </Pressable>
            ))}
          </View>
        </View>
      )}
      {amountEditable && (
        <Field
          label={type === "savings" ? "Savings target (USD)" : "Starting debt (USD)"}
          keyboardType="decimal-pad"
          maxLength={12}
          value={amount}
          onChangeText={setAmount}
          error={errors.amount}
        />
      )}
      <Field
        label="Demo APY (%)"
        value={apy}
        onChangeText={setApy}
        maxLength={7}
        autoCapitalize="none"
        autoCorrect={false}
        help="Optional. Use a plus or minus sign, such as +4.25 or -2. This rate is for display."
        error={errors.apy}
      />
      <Button title={bucket ? "Apply preview changes" : "Add demo bucket"} onPress={submit} />
    </Sheet>
  );
}

const styles = StyleSheet.create({
  note: { color: colors.muted, marginBottom: spacing.medium },
  typeField: { gap: spacing.small, marginBottom: spacing.medium },
  label: { color: colors.ink, fontWeight: "700" },
  options: { flexDirection: "row", flexWrap: "wrap", gap: spacing.small },
  option: {
    flexGrow: 1,
    minHeight: touchTarget,
    alignItems: "center",
    justifyContent: "center",
    paddingHorizontal: spacing.small,
    borderWidth: 1,
    borderColor: colors.controlBorder,
    borderRadius: 12,
  },
  selected: { backgroundColor: colors.greenPale, borderColor: colors.greenDark, borderWidth: 2 },
});
