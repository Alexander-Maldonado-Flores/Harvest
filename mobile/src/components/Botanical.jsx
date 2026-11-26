// Plant (savings) / tree (payoff) that grows with progress. Ported from the
// prototype's Botanical.tsx. Needs react-native-svg.
import { Text, View } from "react-native";
import Svg, { Circle, Ellipse, Path } from "react-native-svg";

const LEAF = "#69a65f";
const DARK = "#3f713b";

export default function Botanical({ type, progress, size = 70, accessibilityLabel }) {
  const name = type === "payoff" ? "Debt pruning tree" : "Savings plant";
  if (!Number.isFinite(progress)) {
    return <Text accessibilityLabel={name + ": progress unavailable"}>Progress unavailable</Text>;
  }
  const label = accessibilityLabel ?? name + ": " + progress + "% progress";
  const clamped = Math.max(0, Math.min(100, progress));
  const stage = clamped >= 100 ? 4 : clamped >= 66 ? 3 : clamped >= 33 ? 2 : clamped > 0 ? 1 : 0;
  const stroke = { stroke: DARK, strokeWidth: 6, strokeLinecap: "round", strokeLinejoin: "round", fill: "none" };

  if (type === "payoff") {
    const branches = Math.max(1, 5 - stage);
    return (
      <View accessible accessibilityRole="image" accessibilityLabel={label}>
        <Svg width={size} height={size} viewBox="0 0 140 140">
          <Path d="M22 119c17-10 78-11 96 0-15 12-82 14-96 0Z" fill="#d7c5a8" />
          <Path d="M65 116c6-27 5-51 3-82h11c-1 31 2 56 8 82Z" fill="#876347" />
          {branches >= 1 && <Path d="M73 65 48 43M72 78 98 55" {...stroke} />}
          {branches >= 2 && <Path d="M72 48 91 27M69 91 45 72" {...stroke} />}
          {branches >= 3 && <Circle cx="46" cy="40" r="20" fill="#5c8b50" stroke={DARK} strokeWidth={2} />}
          {branches >= 4 && <Circle cx="97" cy="49" r="24" fill="#5c8b50" stroke={DARK} strokeWidth={2} />}
          {branches >= 5 && <Circle cx="82" cy="27" r="21" fill="#5c8b50" stroke={DARK} strokeWidth={2} />}
          {stage >= 4 && <Path d="m55 42 11 11 22-25" stroke="#fff" strokeWidth={6} fill="none" strokeLinecap="round" />}
        </Svg>
      </View>
    );
  }

  const leaf = { fill: LEAF, stroke: DARK, strokeWidth: 2 };
  return (
    <View accessible accessibilityRole="image" accessibilityLabel={label}>
      <Svg width={size} height={size} viewBox="0 0 140 140">
        <Path d="M22 119c17-10 78-11 96 0-15 12-82 14-96 0Z" fill="#d7c5a8" />
        {stage === 0 && <Circle cx="70" cy="111" r="5" fill="#8d6549" />}
        {stage >= 1 && <Path d="M71 114c-1-22 0-42 0-61" {...stroke} />}
        {stage >= 1 && <Path d="M70 92C51 91 44 80 44 69c17-1 27 7 27 23Z" {...leaf} />}
        {stage >= 2 && <Path d="M72 76c19-1 27-12 27-25-17 0-27 9-27 25Z" {...leaf} />}
        {stage >= 3 && <Path d="M69 61C53 58 49 47 51 37c15 2 22 10 18 24Z" {...leaf} />}
        {stage >= 4 && (
          <>
            <Circle cx="72" cy="34" r="7" fill="#8d5e2b" />
            {[0, 60, 120, 180, 240, 300].map((r) => (
              <Ellipse key={r} cx="72" cy="21" rx="6" ry="11" fill="#f0c76a" stroke="#c29138" strokeWidth={1.5} transform={`rotate(${r} 72 34)`} />
            ))}
          </>
        )}
      </Svg>
    </View>
  );
}
