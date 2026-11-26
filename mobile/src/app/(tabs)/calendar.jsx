import { useRef, useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import Screen from "../../components/Screen";
import ScheduleActivitySheet from "../../components/ScheduleActivitySheet";
import { Button } from "../../components/Form";
import { cardStyle, colors, spacing, touchTarget } from "../../constants/theme";
const plannedActivities = [
  { id: "savings", date: "2026-11-26", name: "Emergency fund deposit", kind: "Planned deposit", amount: "$75" },
  { id: "payoff", date: "2026-11-28", name: "Laptop payment", kind: "Planned debt payment", amount: "$120" },
  { id: "income", date: "2026-12-01", name: "Payday", kind: "Planned income", amount: "$950" },
];

const weekdays = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const monthFormat = new Intl.DateTimeFormat("en-US", { month: "long", year: "numeric", timeZone: "UTC" });
const dayFormat = new Intl.DateTimeFormat("en-US", { dateStyle: "full", timeZone: "UTC" });

export default function Calendar() {
  const [date, setDate] = useState(new Date(plannedActivities[0].date));
  const [entries, setEntries] = useState([]);
  const [editor, setEditor] = useState(null);
  const nextId = useRef(0);
  const year = date.getUTCFullYear();
  const month = date.getUTCMonth();
  const firstWeekday = new Date(Date.UTC(year, month, 1)).getUTCDay();
  const days = new Date(Date.UTC(year, month + 1, 0)).getUTCDate();
  const weeks = Math.ceil((firstWeekday + days) / 7);
  const selected = date.toISOString().slice(0, 10);
  const schedule = [...plannedActivities, ...entries];
  const activities = schedule.filter((activity) => activity.date === selected);

  function saveActivity(values) {
    const id = editor.activity?.id ?? "session-" + nextId.current++;
    const entry = { ...values, id };
    setEntries((previous) => editor.activity
      ? previous.map((activity) => activity.id === id ? entry : activity)
      : [...previous, entry]);
    setEditor(null);
    setDate(new Date(entry.date));
  }

  return (
    <Screen includeTopInset={false} includeBottomInset={false} contentContainerStyle={styles.content}>
      <Text style={styles.note}>Demo data · One-time plans for this session</Text>
      <Button title="Schedule activity" onPress={() => setEditor({})}
        icon={<Ionicons name="add" size={20} color={colors.paper} />} />
      <View style={[cardStyle, styles.card]}>
        <View style={styles.monthRow}>
          {[-1, 0, 1].map((offset) => offset === 0 ? (
            <Text key={offset} accessibilityRole="header" style={[styles.heading, styles.month]}>{monthFormat.format(date)}</Text>
          ) : (
            <Pressable
              key={offset}
              accessibilityRole="button"
              accessibilityLabel={offset < 0 ? "Previous month" : "Next month"}
              onPress={() => setDate(new Date(Date.UTC(year, month + offset, 1)))}
              style={styles.navButton}
            >
              <Ionicons name={offset < 0 ? "chevron-back" : "chevron-forward"} size={22} color={colors.greenDark} />
            </Pressable>
          ))}
        </View>
        <View style={styles.grid}>
          {weekdays.map((name) => <Text key={name} style={[styles.cell, styles.weekday]}>{name}</Text>)}
          {Array.from({ length: weeks * 7 }, (_, index) => {
            const day = index - firstWeekday + 1;
            if (day < 1 || day > days) return <View key={index} style={styles.cell} />;
            const dayDate = new Date(Date.UTC(year, month, day));
            const key = dayDate.toISOString().slice(0, 10);
            const active = key === selected;
            const hasActivity = schedule.some((activity) => activity.date === key);
            return (
              <Pressable
                key={index}
                accessibilityRole="button"
                accessibilityLabel={dayFormat.format(dayDate) + (hasActivity ? ", planned activity" : "")}
                accessibilityState={{ selected: active }}
                onPress={() => setDate(dayDate)}
                style={[styles.cell, styles.day, active && styles.active]}
              >
                <Text style={[styles.dayText, active && styles.activeText]}>{day}</Text>
                {hasActivity && <View style={[styles.dot, active && styles.activeDot]} />}
              </Pressable>
            );
          })}
        </View>
      </View>
      <Text accessibilityRole="header" style={styles.heading}>{dayFormat.format(date)}</Text>
      {activities.length === 0 && <Text style={[cardStyle, styles.card, styles.note]}>No planned activities for this date.</Text>}
      {activities.map((activity) => {
        const editable = activity.amountInput !== undefined;
        const Row = editable ? Pressable : View;
        return (
          <Row key={activity.id} style={[cardStyle, styles.card, styles.activity]}
            {...(editable ? {
              accessibilityRole: "button",
              accessibilityLabel: "Edit " + activity.name + ", " + activity.kind + ", " + activity.amount,
              onPress: () => setEditor({ activity }),
            } : {})}>
            <View style={styles.description}>
              <Text style={styles.heading}>{activity.name}</Text>
              <Text style={styles.note}>{activity.kind} · {editable ? "This session" : "Sample"}</Text>
            </View>
            <Text style={styles.heading}>{activity.amount}</Text>
            {editable && <Ionicons name="chevron-forward" color={colors.muted} size={16} />}
          </Row>
        );
      })}
      {editor && (
        <ScheduleActivitySheet
          activity={editor.activity}
          selectedDate={selected}
          close={() => setEditor(null)}
          save={saveActivity}
          remove={() => {
            setEntries((previous) => previous.filter((activity) => activity.id !== editor.activity.id));
            setEditor(null);
          }}
        />
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: { gap: spacing.medium },
  card: { padding: spacing.small },
  monthRow: { flexDirection: "row", alignItems: "center" },
  month: { flex: 1, textAlign: "center" },
  navButton: { width: touchTarget, minHeight: touchTarget, justifyContent: "center", alignItems: "center" },
  grid: { flexDirection: "row", flexWrap: "wrap" },
  cell: { width: "14.285%" },
  weekday: { textAlign: "center", color: colors.muted, paddingVertical: spacing.small, fontSize: 11 },
  day: { minHeight: touchTarget, alignItems: "center", justifyContent: "center", borderRadius: 12 },
  dayText: { color: colors.ink, fontWeight: "600" },
  active: { backgroundColor: colors.greenDark },
  activeText: { color: colors.paper },
  dot: { width: 5, height: 5, borderRadius: 3, backgroundColor: colors.greenDark, marginTop: 2 },
  activeDot: { backgroundColor: colors.paper },
  activity: { flexDirection: "row", alignItems: "center", padding: spacing.medium, gap: spacing.small },
  description: { flex: 1, gap: 4 },
  heading: { color: colors.ink, fontSize: 17, fontWeight: "700" },
  note: { color: colors.muted },
});
