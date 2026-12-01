import { useEffect, useRef, useState } from "react";
import { Stack } from "expo-router";
import { StyleSheet, Text, View } from "react-native";

import Screen from "../components/Screen";
import {
  Button,
  Field,
  Chips,
  ErrorText,
} from "../components/Form";

import { get } from "../services/api";

import {
  getTransactions,
  createTransaction,
} from "../services/transactionService";

import {
  getAllocations,
  createAllocation,
} from "../services/allocationService";

import {
  parseCents,
  localToday,
  validateDate,
} from "../services/financialInput";

import {
  formatGardenCents,
} from "../services/gardenService";

import {
  useBucketPreview,
} from "../state/BucketPreviewProvider";

import {
  cardStyle,
  colors,
  spacing,
} from "../constants/theme";

export default function Transactions() {
  const { buckets, refresh } = useBucketPreview();

  const [accounts, setAccounts] = useState([]);
  const [transactions, setTransactions] = useState([]);
  const [allocations, setAllocations] = useState([]);

  const [accountId, setAccountId] = useState(null);
  const [type, setType] = useState("deposit");
  const [amount, setAmount] = useState("");
  const [date, setDate] = useState(localToday);
  const [description, setDescription] = useState("");

  const [depositId, setDepositId] = useState(null);
  const [bucketId, setBucketId] = useState(null);
  const [allocationAmount, setAllocationAmount] = useState("");

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [loadError, setLoadError] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const busy = useRef(false);

  async function load() {
    setLoading(true);
    setLoadError("");

    try {
      const [a, t, l] = await Promise.all([
        get("/accounts"),
        getTransactions(),
        getAllocations(),
      ]);

      if (![a, t, l].every(Array.isArray)) {
        throw new Error("Invalid financial response.");
      }

      setAccounts(a);
      setTransactions(t);
      setAllocations(l);

      setAccountId((previous) =>
        a.some((account) => account.id === previous)
          ? previous
          : a[0]?.id ?? null
      );
    } catch (err) {
      setLoadError(err.message || "Unable to load transactions.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    refresh();
  }, [refresh]);

  function remaining(transaction) {
    const allocated = allocations
      .filter((entry) => entry.transaction_id === transaction.id)
      .reduce((total, entry) => total + entry.amount_cents, 0);

    return transaction.amount_cents - allocated;
  }

  const deposits = transactions.filter(
    (entry) =>
      entry.transaction_type === "deposit" &&
      remaining(entry) > 0
  );

  async function saveTransaction() {
    if (busy.current || loading || loadError) return;

    setError("");
    setNotice("");

    busy.current = true;
    setSaving(true);

    try {
      if (!accountId) {
        throw new Error("Select an account.");
      }

      const cents = parseCents(amount);
      const day = validateDate(date);

      if (day > localToday()) {
        throw new Error("Use Calendar for future transactions.");
      }

      await createTransaction({
        account_id: accountId,
        transaction_type: type,
        amount_cents: cents,
        transaction_date: day,
        description: description.trim() || null,
      });

      setAmount("");
      setDescription("");
      setNotice("Transaction recorded successfully.");

      await load();
    } catch (err) {
      setError(
        err.message + " Check transaction history before retrying."
      );
    } finally {
      busy.current = false;
      setSaving(false);
    }
  }

  async function saveAllocation() {
    if (busy.current || loading || loadError) return;

    setError("");
    setNotice("");

    busy.current = true;
    setSaving(true);

    try {
      const deposit = deposits.find(
        (entry) => entry.id === depositId
      );

      if (!deposit || !buckets.some((b) => b.id === bucketId)) {
        throw new Error("Select a deposit and savings bucket.");
      }

      const cents = parseCents(allocationAmount);

      if (cents > remaining(deposit)) {
        throw new Error("Amount exceeds the unallocated deposit.");
      }

      await createAllocation({
        transaction_id: deposit.id,
        bucket_id: bucketId,
        amount_cents: cents,
      });

      setAllocationAmount("");
      setDepositId(null);
      setNotice("Savings allocation recorded successfully.");

      await load();

      if (!(await refresh())) {
        setNotice("Allocation saved. Refresh the Garden to view it.");
      }
    } catch (err) {
      setError(
        err.message + " Refresh records before retrying."
      );
    } finally {
      busy.current = false;
      setSaving(false);
    }
  }

  return (
    <Screen
      includeTopInset={false}
      contentContainerStyle={styles.content}
    >
      <Stack.Screen options={{ title: "Transactions" }} />

      <Text style={styles.heading}>Financial activity</Text>

      <Button
        title="Refresh records"
        kind="secondary"
        disabled={saving || loading}
        onPress={() => {
          load();
          refresh();
        }}
      />

      {notice ? <Text style={styles.notice}>{notice}</Text> : null}

      {loading ? (
        <Text style={styles.note}>Loading financial records...</Text>
      ) : loadError ? (
        <View style={[cardStyle, styles.card]}>
          <ErrorText>{loadError}</ErrorText>
          <Button title="Try again" onPress={load} />
        </View>
      ) : (
        <>
          <View style={[cardStyle, styles.card]}>
            <Text style={styles.heading}>Record transaction</Text>

            <Chips
              label="Account"
              options={accounts.map((account) => ({
                value: account.id,
                label: account.name,
              }))}
              value={accountId}
              onChange={setAccountId}
              disabled={saving}
            />

            <Chips
              label="Transaction type"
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
              label="Date (YYYY-MM-DD)"
              value={date}
              onChangeText={setDate}
              editable={!saving}
            />

            <Field
              label="Description (optional)"
              value={description}
              onChangeText={setDescription}
              editable={!saving}
              maxLength={80}
            />

            <Button
              title={saving ? "Saving..." : "Record transaction"}
              disabled={saving || !accounts.length}
              onPress={saveTransaction}
            />
          </View>

          <View style={[cardStyle, styles.card]}>
            <Text style={styles.heading}>Allocate savings</Text>

            <Text style={styles.note}>
              Assign part of an existing deposit to a savings
              bucket. This does not create another deposit.
            </Text>

            <Chips
              label="Available deposits"
              options={deposits.map((entry) => ({
                value: entry.id,
                label:
                  (entry.description || "Deposit #" + entry.id) +
                  " — " +
                  formatGardenCents(remaining(entry)),
              }))}
              value={depositId}
              onChange={setDepositId}
              disabled={saving}
            />

            <Chips
              label="Savings bucket"
              options={buckets.map((bucket) => ({
                value: bucket.id,
                label: bucket.name,
              }))}
              value={bucketId}
              onChange={setBucketId}
              disabled={saving}
            />

            <Field
              label="Allocation amount (USD)"
              value={allocationAmount}
              onChangeText={setAllocationAmount}
              keyboardType="decimal-pad"
              editable={!saving}
            />

            <Button
              title="Allocate savings"
              disabled={saving || !deposits.length || !buckets.length}
              onPress={saveAllocation}
            />
          </View>

          <ErrorText>{error}</ErrorText>

          <Text style={styles.heading}>Transaction history</Text>

          {!transactions.length && (
            <Text style={styles.note}>No transactions recorded.</Text>
          )}

          {transactions.map((entry) => (
            <View key={entry.id} style={[cardStyle, styles.card]}>
              <Text style={styles.heading}>
                {entry.description || entry.transaction_type}
              </Text>

              <Text style={styles.note}>
                {entry.transaction_date} · {
                  accounts.find((a) => a.id === entry.account_id)?.name ||
                  "Account #" + entry.account_id
                }
              </Text>

              <Text style={styles.amount}>
                {entry.transaction_type === "withdrawal" ? "-" : "+"}
                {formatGardenCents(entry.amount_cents)}
              </Text>
            </View>
          ))}
        </>
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: { gap: spacing.medium },
  card: { padding: spacing.medium, gap: spacing.small },
  heading: { color: colors.ink, fontSize: 19, fontWeight: "700" },
  note: { color: colors.muted },
  notice: { color: colors.greenDark, fontWeight: "600" },
  amount: { color: colors.greenDark, fontSize: 20, fontWeight: "700" },
});