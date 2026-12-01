import { useCallback, useEffect, useRef, useState } from "react";

import { useRouter } from "expo-router";

import {
  Pressable,
  StyleSheet,
  Text,
  View,
} from "react-native";

import { Ionicons } from "@expo/vector-icons";

import Screen from "../../components/Screen";
import ScheduleActivitySheet from "../../components/ScheduleActivitySheet";
import { Button } from "../../components/Form";

import { get } from "../../services/api";
import { getCalendarEvents } from "../../services/calendarService";
import { localToday } from "../../services/financialInput";
import { formatGardenCents } from "../../services/gardenService";

import {
  cardStyle,
  colors,
  spacing,
  touchTarget,
} from "../../constants/theme";

const weekdays = [
  "Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat",
];

const monthFormat = new Intl.DateTimeFormat("en-US", {
  month: "long",
  year: "numeric",
  timeZone: "UTC",
});

const dayFormat = new Intl.DateTimeFormat("en-US", {
  dateStyle: "full",
  timeZone: "UTC",
});

export default function Calendar() {
  const router = useRouter();

  const [date, setDate] = useState(
    () => new Date(localToday())
  );

  const [accounts, setAccounts] = useState([]);
  const [events, setEvents] = useState([]);
  const [editor, setEditor] = useState(false);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const requestId = useRef(0);

  const year = date.getUTCFullYear();
  const month = date.getUTCMonth();

  const firstWeekday =
    new Date(Date.UTC(year, month, 1)).getUTCDay();

  const days =
    new Date(Date.UTC(year, month + 1, 0)).getUTCDate();

  const weeks = Math.ceil((firstWeekday + days) / 7);

  const selected = date.toISOString().slice(0, 10);

  const startDate = new Date(
    Date.UTC(year, month, 1)
  ).toISOString().slice(0, 10);

  const endDate = new Date(
    Date.UTC(year, month + 1, 0)
  ).toISOString().slice(0, 10);

  const refresh = useCallback(async () => {
    const current = ++requestId.current;

    setLoading(true);
    setError("");

    try {
      const [accountData, eventData] = await Promise.all([
        get("/accounts"),
        getCalendarEvents(startDate, endDate),
      ]);

      if (
        !Array.isArray(accountData) ||
        !Array.isArray(eventData)
      ) {
        throw new Error("Invalid Calendar response.");
      }

      if (current !== requestId.current) return;

      setAccounts(accountData);
      setEvents(eventData);
    } catch (err) {
      if (current === requestId.current) {
        setError(err.message || "Calendar unavailable.");
        setEvents([]);
      }
    } finally {
      if (current === requestId.current) {
        setLoading(false);
      }
    }
  }, [startDate, endDate]);

  useEffect(() => {
    refresh();

    return () => {
      requestId.current++;
    };
  }, [refresh]);

  const activities = events.filter(
    (event) => event.transaction_date === selected
  );

  function saveActivity(schedule) {
    setEditor(false);
    setNotice("Scheduled activity saved.");

    const nextDate = new Date(schedule.start_date);

    if (
      nextDate.getUTCFullYear() === year &&
      nextDate.getUTCMonth() === month
    ) {
      setDate(nextDate);
      refresh();
    } else {
      setLoading(true);
      setEvents([]);
      setDate(nextDate);
    }
  }

  return (
    <Screen
      includeTopInset={false}
      includeBottomInset={false}
      contentContainerStyle={styles.content}
    >
      <Text style={styles.heading}>Financial Calendar</Text>

      <Text style={styles.note}>
        Planned financial activity from your saved schedules.
      </Text>

      <Button
        title="Record transaction"
        kind="secondary"
        onPress={() => router.push("/transactions")}
      />

      <Button
        title="Schedule activity"
        disabled={loading || !!error || !accounts.length}
        onPress={() => {
          setNotice("");
          setEditor(true);
        }}
        icon={<Ionicons name="add" size={20} color={colors.paper} />}
      />

      <Button
        title="Refresh calendar"
        kind="secondary"
        onPress={refresh}
      />

      {notice ? (
        <Text style={styles.notice}>{notice}</Text>
      ) : null}

      <View style={[cardStyle, styles.card]}>
        <View style={styles.monthRow}>
          {[-1, 0, 1].map((offset) =>
            offset === 0 ? (
              <Text
                key={offset}
                accessibilityRole="header"
                style={[styles.heading, styles.month]}
              >
                {monthFormat.format(date)}
              </Text>
            ) : (
              <Pressable
                key={offset}
                accessibilityRole="button"
                accessibilityLabel={
                  offset < 0 ? "Previous month" : "Next month"
                }
                onPress={() => {
                  setEvents([]);
                  setLoading(true);
                  setDate(
                    new Date(Date.UTC(year, month + offset, 1))
                  );
                }}
                style={styles.navButton}
              >
                <Ionicons
                  name={offset < 0 ? "chevron-back" : "chevron-forward"}
                  size={22}
                  color={colors.greenDark}
                />
              </Pressable>
            )
          )}
        </View>

        <View style={styles.grid}>
          {weekdays.map((name) => (
            <Text
              key={name}
              style={[styles.cell, styles.weekday]}
            >
              {name}
            </Text>
          ))}

          {Array.from({ length: weeks * 7 }, (_, index) => {
            const day = index - firstWeekday + 1;

            if (day < 1 || day > days) {
              return <View key={index} style={styles.cell} />;
            }

            const dayDate = new Date(
              Date.UTC(year, month, day)
            );

            const key = dayDate.toISOString().slice(0, 10);
            const active = key === selected;

            const hasActivity =
              !loading &&
              !error &&
              events.some((event) => event.transaction_date === key);

            return (
              <Pressable
                key={index}
                accessibilityRole="button"
                accessibilityLabel={
                  dayFormat.format(dayDate) +
                  (hasActivity ? ", planned activity" : "")
                }
                accessibilityState={{ selected: active }}
                onPress={() => setDate(dayDate)}
                style={[
                  styles.cell,
                  styles.day,
                  active && styles.active,
                ]}
              >
                <Text
                  style={[
                    styles.dayText,
                    active && styles.activeText,
                  ]}
                >
                  {day}
                </Text>

                {hasActivity && (
                  <View
                    style={[
                      styles.dot,
                      active && styles.activeDot,
                    ]}
                  />
                )}
              </Pressable>
            );
          })}
        </View>
      </View>

      <Text style={styles.heading}>
        {dayFormat.format(date)}
      </Text>

      {loading ? (
        <Text style={styles.note}>
          Loading planned activities...
        </Text>
      ) : error ? (
        <View style={[cardStyle, styles.card]}>
          <Text style={styles.heading}>Calendar unavailable</Text>
          <Text style={styles.note}>{error}</Text>
          <Button title="Try again" onPress={refresh} />
        </View>
      ) : !activities.length ? (
        <Text style={[cardStyle, styles.card, styles.note]}>
          No planned activities for this date.
        </Text>
      ) : (
        activities.map((activity) => (
          <View
            key={activity.event_id}
            style={[cardStyle, styles.card, styles.activity]}
          >
            <View style={styles.description}>
              <Text style={styles.heading}>
                {activity.description || "Scheduled activity"}
              </Text>

              <Text style={styles.note}>
                {activity.transaction_type === "deposit"
                  ? "Planned deposit"
                  : "Planned withdrawal"}
                {" · "}
                {activity.frequency}
              </Text>

              <Text style={styles.note}>
                {accounts.find(
                  (account) => account.id === activity.account_id
                )?.name || "Account #" + activity.account_id}
              </Text>
            </View>

            <Text style={styles.heading}>
              {activity.transaction_type === "withdrawal" ? "-" : "+"}
              {formatGardenCents(activity.amount_cents)}
            </Text>
          </View>
        ))
      )}

      {editor && (
        <ScheduleActivitySheet
          accounts={accounts}
          selectedDate={selected}
          close={() => setEditor(false)}
          save={saveActivity}
        />
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: { gap: spacing.medium },
  card: { padding: spacing.small },

  monthRow: {
    flexDirection: "row",
    alignItems: "center",
  },

  month: { flex: 1, textAlign: "center" },

  navButton: {
    width: touchTarget,
    minHeight: touchTarget,
    justifyContent: "center",
    alignItems: "center",
  },

  grid: {
    flexDirection: "row",
    flexWrap: "wrap",
  },

  cell: { width: "14.285%" },

  weekday: {
    textAlign: "center",
    color: colors.muted,
    paddingVertical: spacing.small,
    fontSize: 11,
  },

  day: {
    minHeight: touchTarget,
    alignItems: "center",
    justifyContent: "center",
    borderRadius: 12,
  },

  dayText: {
    color: colors.ink,
    fontWeight: "600",
  },

  active: { backgroundColor: colors.greenDark },
  activeText: { color: colors.paper },

  dot: {
    width: 5,
    height: 5,
    borderRadius: 3,
    backgroundColor: colors.greenDark,
    marginTop: 2,
  },

  activeDot: { backgroundColor: colors.paper },

  activity: {
    flexDirection: "row",
    alignItems: "center",
    padding: spacing.medium,
    gap: spacing.small,
  },

  description: { flex: 1, gap: 4 },

  heading: {
    color: colors.ink,
    fontSize: 17,
    fontWeight: "700",
  },

  note: { color: colors.muted },

  notice: {
    color: colors.greenDark,
    fontWeight: "600",
  },
});