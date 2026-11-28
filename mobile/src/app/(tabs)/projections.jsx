import { useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import Svg, { Circle, Line, Polygon, Polyline } from "react-native-svg";
import Screen from "../../components/Screen";
import { Button } from "../../components/Form";
import { cardStyle, colors, spacing, touchTarget } from "../../constants/theme";
import { forecastMonths, forecastScenarios, formatPreviewBalance } from "../../constants/planningPreview";

const views = ["Projection", "Saved", "Compare"];
const lineColors = [colors.greenDark, colors.payoff];
const pointX = (index) => 10 + index * 52;
const pointY = (value) => 102 - ((value - 900) / 2700) * 86;
const plotPoints = (entry) => entry.values.map((value, index) => [pointX(index), pointY(value)].join(",")).join(" ");

export default function Forecast() {
  const [view, setView] = useState("Projection");
  const [scenario, setScenario] = useState(null);
  const [month, setMonth] = useState(forecastMonths.length - 1);
  const shown = view === "Compare" ? forecastScenarios : scenario ? [scenario] : [];

  return (
    <Screen includeTopInset={false} includeBottomInset={false} contentContainerStyle={styles.content}>
      <Text style={styles.note}>Sample data · Hypothetical projections</Text>
      <View accessibilityRole="tablist" style={styles.controls}>
        {views.map((name) => (
          <Pressable
            key={name}
            accessibilityRole="tab"
            accessibilityState={{ selected: view === name }}
            onPress={() => setView(name)}
            style={[styles.choice, view === name && styles.selected]}
          >
            <Text style={[styles.choiceText, view === name && styles.selectedText]}>{name}</Text>
          </Pressable>
        ))}
      </View>
      {view === "Projection" && !scenario ? (
        <View style={[cardStyle, styles.card]}>
          <Text accessibilityRole="header" style={styles.heading}>Choose a starting point</Text>
          <Text style={styles.note}>Explore fixed examples with demo balances and dates.</Text>
          {forecastScenarios.map((entry) => (
            <View key={entry.id} style={styles.entry}>
              <Button title={entry.action} onPress={() => {
                setScenario(entry);
                setMonth(forecastMonths.length - 1);
              }} />
              <Text style={styles.note}>{entry.description}</Text>
            </View>
          ))}
        </View>
      ) : view === "Saved" ? (
        <>
          <Text accessibilityRole="header" style={styles.heading}>Sample saved scenarios</Text>
          {forecastScenarios.map((entry) => (
            <Pressable
              key={entry.id}
              accessibilityRole="button"
              accessibilityLabel={"Open " + entry.name}
              onPress={() => {
                setScenario(entry);
                setMonth(forecastMonths.length - 1);
                setView("Projection");
              }}
              style={[cardStyle, styles.card]}
            >
              <Text style={styles.heading}>{entry.name}</Text>
              <Text style={styles.note}>{formatPreviewBalance(entry.values.at(-1))} by April 2027</Text>
            </Pressable>
          ))}
        </>
      ) : (
        <View style={[cardStyle, styles.card]}>
          <Text accessibilityRole="header" style={styles.heading}>Harvest Projected Balance</Text>
          <Text style={styles.note}>{forecastMonths[month].date}</Text>
          <View accessibilityLiveRegion="polite" style={styles.results}>
            {shown.map((entry) => (
              <View key={entry.id} style={styles.result}>
                <Text style={styles.note}>{entry.name}</Text>
                <Text style={[styles.balance, { color: lineColors[forecastScenarios.indexOf(entry)] }]}>
                  {formatPreviewBalance(entry.values[month])}
                </Text>
              </View>
            ))}
          </View>
          <View accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
            <Svg width="100%" height={145} viewBox="0 0 280 120" preserveAspectRatio="none">
              {[20, 60, 100].map((y) => (
                <Line key={y} x1={10} y1={y} x2={270} y2={y} stroke={colors.line} />
              ))}
              {shown.length === 1 && <Polygon points={"10,100 " + plotPoints(shown[0]) + " 270,100"} fill={lineColors[forecastScenarios.indexOf(shown[0])]} fillOpacity={0.13} />}
              <Line x1={pointX(month)} x2={pointX(month)} y1={10} y2={105} stroke={colors.controlBorder} strokeDasharray="3 4" />
              {shown.map((entry) => (
                <Polyline
                  key={entry.id}
                  points={plotPoints(entry)}
                  fill="none"
                  stroke={lineColors[forecastScenarios.indexOf(entry)]}
                  strokeWidth={3}
                />
              ))}
              {shown.map((entry) => (
                <Circle key={entry.id} cx={pointX(month)} cy={pointY(entry.values[month])}
                  r={4} fill={colors.paper} stroke={lineColors[forecastScenarios.indexOf(entry)]} strokeWidth={2} />
              ))}
            </Svg>
          </View>
          <Text accessibilityRole="header" style={styles.heading}>Inspect month</Text>
          <View style={styles.controls}>
            {forecastMonths.map((name, index) => (
              <Pressable
                key={name.date}
                accessibilityRole="button"
                accessibilityLabel={name.date}
                accessibilityState={{ selected: index === month }}
                onPress={() => setMonth(index)}
                style={[styles.choice, index === month && styles.selected]}
              >
                <Text style={[styles.choiceText, index === month && styles.selectedText]}>{name.short}</Text>
              </Pressable>
            ))}
          </View>
          {view === "Projection" && <Button title="Change starting point" kind="secondary" onPress={() => setScenario(null)} />}
        </View>
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: { gap: spacing.medium },
  card: { padding: spacing.medium, gap: spacing.small },
  entry: { gap: spacing.small, marginTop: spacing.small },
  controls: { flexDirection: "row", flexWrap: "wrap", gap: 4 },
  choice: {
    flexGrow: 1,
    minWidth: touchTarget,
    minHeight: touchTarget,
    paddingHorizontal: 8,
    justifyContent: "center",
    alignItems: "center",
    borderRadius: 12,
    backgroundColor: colors.greenPale,
  },
  selected: { backgroundColor: colors.greenDark },
  choiceText: { color: colors.greenDark, fontWeight: "700" },
  selectedText: { color: colors.paper },
  results: { flexDirection: "row", flexWrap: "wrap", gap: spacing.medium },
  result: { flexGrow: 1 },
  balance: { fontSize: 26, fontWeight: "800" },
  note: { color: colors.muted },
  heading: { color: colors.ink, fontSize: 17, fontWeight: "700" },
});
