import { useRef, useState } from "react";
import { Text, StyleSheet } from "react-native";

import Sheet from "./Sheet";
import {
  Button,
  ErrorText,
  Field,
  Chips,
} from "./Form";

import { createSchedule } from "../services/scheduleService";

import {
  parseCents,
  validateDate,
} from "../services/financialInput";

import { colors, spacing } from "../constants/theme";

const frequencies = [
  { value: "once", label: "Once" },
  { value: "daily", label: "Daily" },
  { value: "weekly", label: "Weekly" },
  { value: "biweekly", label: "Every 2 weeks" },
  { value: "monthly", label: "Monthly" },
  { value: "yearly", label: "Yearly" },
];

export default function ScheduleActivitySheet({
  accounts,
  selectedDate,
  close,
  save,
}) {
  const [accountId, setAccountId] = useState(
    accounts[0]?.id ?? null
  );

  const [name, setName] = useState("");
  const [date, setDate] = useState(selectedDate);
  const [endDate, setEndDate] = useState("");
  const [amount, setAmount] = useState("");
  const [type, setType] = useState("deposit");
  const [frequency, setFrequency] = useState("once");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const busy = useRef(false);

  async function submit() {
    if (busy.current) return;

    busy.current = true;
    setSaving(true);
    setError("");

    try {
      if (!accountId) {
        throw new Error("Select a financial account.");
      }

      if (!name.trim()) {
        throw new Error("Enter an activity name.");
      }

      const start = validateDate(date);

      const end =
        frequency !== "once" && endDate.trim()
          ? validateDate(endDate)
          : null;

      if (end && end < start) {
        throw new Error("End date cannot precede start date.");
      }

      const schedule = await createSchedule({
        account_id: accountId,
        transaction_type: type,
        amount_cents: parseCents(amount),
        description: name.trim(),
        frequency,
        start_date: start,
        end_date: end,
      });

      save(schedule);
    } catch (err) {
      setError(
        err.message + " Check the Calendar before retrying."
      );
    } finally {
      busy.current = false;
      setSaving(false);
    }
  }

  return (
    <Sheet
      title="Schedule activity"
      close={() => {
        if (!busy.current) close();
      }}
    >
      <Text style={styles.note}>
        Plan future financial activity. Scheduled activity
        does not change your current account balance.
      </Text>

      <Field
        label="Activity name"
        value={name}
        onChangeText={setName}
        maxLength={80}
        editable={!saving}
      />

      <Chips
        label="Financial account"
        options={accounts.map((account) => ({
          value: account.id,
          label: account.name,
        }))}
        value={accountId}
        onChange={setAccountId}
        disabled={saving}
      />

      <Chips
        label="Activity type"
        options={[
          { value: "deposit", label: "Deposit" },
          { value: "withdrawal", label: "Withdrawal" },
        ]}
        value={type}
        onChange={setType}
        disabled={saving}
      />

      <Field
        label="Amount (USD)"
        value={amount}
        onChangeText={setAmount}
        keyboardType="decimal-pad"
        editable={!saving}
      />

      <Field
        label="Start date (YYYY-MM-DD)"
        value={date}
        onChangeText={setDate}
        maxLength={10}
        editable={!saving}
      />

      <Chips
        label="Frequency"
        options={frequencies}
        value={frequency}
        onChange={setFrequency}
        disabled={saving}
      />

      {frequency !== "once" && (
        <Field
          label="End date (optional)"
          value={endDate}
          onChangeText={setEndDate}
          placeholder="YYYY-MM-DD"
          maxLength={10}
          editable={!saving}
        />
      )}

      <ErrorText>{error}</ErrorText>

      <Button
        title={saving ? "Saving..." : "Add to schedule"}
        disabled={saving || !accounts.length}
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
});