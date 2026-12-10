//Retrieves account data from the backend when the dashboard loads
import { useEffect, useState } from "react";
import { useRouter } from "expo-router";
import { Pressable, StyleSheet, Text, View } from "react-native";
import Botanical from "../../components/Botanical";
import Screen from "../../components/Screen";
import { gardenPreview } from "../../constants/gardenPreview";
import { calculateTrackedFunds, formatCents, getAccounts } from "../../services/accountService";
import { cardStyle, colors, serif, spacing, touchTarget } from "../../constants/theme";

export default function Dashboard() {
  const router = useRouter();
  const [amountsVisible, setAmountsVisible] = useState(true);
  const [accounts, setAccounts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    getAccounts()
      .then((data) => setAccounts(data))
      .catch((err) => setError(err.message || "Failed to fetch accounts"))
      .finally(() => setLoading(false));
  }, []);
//calculate tracked funds from the retrieved accounts
  const trackedFunds = calculateTrackedFunds(accounts);
  //uses sample bucket data for the garden preview
  const visibleAmount = (amount) => amountsVisible ? amount : "Hidden";
  return (
    <Screen includeBottomInset={false} contentContainerStyle={styles.content}>
      <View>
        <Text accessibilityRole="header" style={styles.brand}>Harvest</Text>
        <Text style={styles.slogan}>You reap what you sow.</Text>
      </View>
      <Text style={styles.note}>Sample data · Backend connection pending</Text>
      {loading && <Text style={styles.note}>Loading accounts…</Text>}
      {error && <Text style={styles.note}>Could not load accounts: {error}</Text>}

      <View style={[cardStyle, styles.balanceCard]}>
        <View style={styles.balanceHeader}>
          <Text accessibilityRole="header" style={[styles.heading, styles.balanceTitle]}>Harvest Balance</Text>
          <Pressable
            accessibilityRole="button"
            onPress={() => setAmountsVisible((visible) => !visible)}
            style={styles.privacyButton}
          >
            <Text style={styles.privacyText}>{amountsVisible ? "Hide amounts" : "Show amounts"}</Text>
          </Pressable>
        </View>
        <Text style={styles.balance}>{visibleAmount(formatCents(trackedFunds))}</Text>
        <View style={styles.breakdown}>
          <View style={styles.breakdownItem}>
            <Text style={styles.note}>Tracked funds</Text>
            <Text style={styles.breakdownAmount}>{visibleAmount(formatCents(trackedFunds))}</Text>
          </View>
          <View style={styles.breakdownItem}>
            <Text style={styles.note}>Outstanding debt</Text>
            <Text style={styles.breakdownAmount}>{visibleAmount("Not tracked yet")}</Text>
          </View>
        </View>
        <Text style={styles.note}>Tracked funds minus outstanding debt</Text>
      </View>

      <View style={[cardStyle, styles.card]}>
        <Text accessibilityRole="header" style={styles.heading}>Your garden</Text>
        <View style={styles.garden}>
          {gardenPreview.buckets.map((bucket) => (
            <View key={bucket.id} style={styles.plant}>
              <Botanical
                type={bucket.type}
                progress={bucket.progress}
                accessibilityLabel={amountsVisible ? undefined : bucket.type === "payoff" ? "Debt pruning tree" : "Savings plant"}
              />
              <Text style={styles.plantName}>{bucket.name}</Text>
            </View>
          ))}
        </View>
        <Pressable
          accessibilityRole="button"
          onPress={() => router.navigate("/(tabs)/buckets")}
          style={styles.button}
        >
          <Text style={styles.buttonText}>View buckets and goals</Text>
        </Pressable>
      </View>
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: { gap: spacing.medium },
  brand: { color: colors.greenDark, fontSize: 32, fontWeight: "800" },
  slogan: { color: colors.ink, fontFamily: serif, fontStyle: "italic", fontSize: 18 },
  note: { color: colors.muted },
  balanceCard: { backgroundColor: colors.greenPale, padding: spacing.medium, gap: spacing.small },
  balance: { color: colors.greenDark, fontSize: 34, fontWeight: "800" },
  balanceHeader: { flexDirection: "row", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center" },
  balanceTitle: { flexShrink: 1 },
  privacyButton: { minHeight: touchTarget, justifyContent: "center", paddingHorizontal: spacing.small },
  privacyText: { color: colors.greenDark, fontWeight: "700" },
  breakdown: { flexDirection: "row", flexWrap: "wrap", gap: spacing.medium },
  breakdownItem: { flexGrow: 1, gap: 4 },
  breakdownAmount: { color: colors.ink, fontSize: 18, fontWeight: "700" },
  card: { padding: spacing.medium, gap: spacing.medium },
  heading: { color: colors.ink, fontSize: 20, fontWeight: "700" },
  garden: { flexDirection: "row", flexWrap: "wrap", gap: spacing.medium },
  plant: { flexBasis: 78, flexGrow: 1, alignItems: "center", gap: spacing.small },
  plantName: { color: colors.ink, textAlign: "center" },
  button: {
    minHeight: touchTarget,
    justifyContent: "center",
    alignItems: "center",
    backgroundColor: colors.greenDark,
    padding: spacing.small,
    borderRadius: 12,
  },
  buttonText: { color: colors.paper, fontWeight: "700", textAlign: "center" },
});