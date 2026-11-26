import { useState } from "react";
import { Alert, Pressable, StyleSheet, Text, View } from "react-native";
import { Button, ErrorText, Field } from "./Form";
import Sheet from "./Sheet";
import { colors, spacing, touchTarget } from "../constants/theme";

const kinds = ["Deposit", "Withdrawal", "Income", "Expense", "Debt payment"].map((name) => ({
  value: "Planned " + name.toLowerCase(),
  label: name,
}));
const dollars = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });

export default function ScheduleActivitySheet({ activity, selectedDate, close, save, remove }) {
  const [name, setName] = useState(activity?.name ?? "");
  const [date, setDate] = useState(activity?.date ?? selectedDate);
  const [amount, setAmount] = useState(activity?.amountInput ?? "");
  const [kind, setKind] = useState(activity?.kind ?? kinds[0].value);
  const [error, setError] = useState("");

  function submit() {
    const input = amount.trim();
    if (!name.trim()) {
      setError("Enter an activity name.");
      return;
    }
    if (!/^\d{1,9}(?:\.\d{1,2})?$/.test(input) || Number(input) <= 0) {
      setError("Enter a positive dollar amount with up to two decimal places.");
      return;
    }
    const day = date.trim();
    const parsed = new Date(day);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(day) || day < "1900-01-01" || !Number.isFinite(parsed.getTime()) || parsed.toISOString().slice(0, 10) !== day) {
      setError("Enter a valid date from 1900 onward in YYYY-MM-DD format.");
      return;
    }
    save({ name: name.trim(), kind, date: day, amountInput: input, amount: dollars.format(Number(input)) });
  }

  return (
    <Sheet title={activity ? "Edit planned activity" : "Schedule activity"} close={close}>
      <Text style={styles.note}>One-time demo activity · This session only</Text>
      <Field label="Activity name" value={name} onChangeText={setName} maxLength={80} />
      <View style={styles.types}>
        <Text style={styles.label}>Activity type</Text>
        <View accessibilityRole="radiogroup" style={styles.options}>
          {kinds.map(({ value, label }) => (
            <Pressable key={value} accessibilityRole="radio" accessibilityState={{ checked: kind === value }}
              onPress={() => setKind(value)} style={[styles.option, kind === value && styles.selected]}>
              <Text style={styles.label}>{label}</Text>
            </Pressable>
          ))}
        </View>
      </View>
      <Field label="Amount (USD)" value={amount} onChangeText={setAmount} keyboardType="decimal-pad" maxLength={12} />
      <Field label="Date (YYYY-MM-DD)" value={date} onChangeText={setDate} maxLength={10} autoCorrect={false} />
      <ErrorText>{error}</ErrorText>
      <View style={styles.actions}>
        <Button title={activity ? "Save changes" : "Add to schedule"} onPress={submit} />
        {activity && (
          <Button title="Remove activity" kind="secondary" onPress={() => Alert.alert(
            "Remove planned activity?",
            activity.name,
            [{ text: "Keep", style: "cancel" }, { text: "Remove", style: "destructive", onPress: remove }],
          )} />
        )}
      </View>
    </Sheet>
  );
}

const styles = StyleSheet.create({
  note: { color: colors.muted, marginBottom: spacing.medium },
  actions: { gap: spacing.small },
  types: { gap: spacing.small, marginBottom: spacing.medium },
  label: { color: colors.ink, fontWeight: "700" },
  options: { flexDirection: "row", flexWrap: "wrap", gap: spacing.small },
  option: { minHeight: touchTarget, justifyContent: "center", paddingHorizontal: 12, borderWidth: 1, borderColor: colors.controlBorder, borderRadius: 12 },
  selected: { backgroundColor: colors.greenPale, borderColor: colors.greenDark, borderWidth: 2 },
});
