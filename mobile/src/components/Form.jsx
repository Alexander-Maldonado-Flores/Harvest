import { Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { colors, spacing, touchTarget } from "../constants/theme";

export function Field({ label, style, inputStyle, error, help, editable = true, accessibilityLabel, ...props }) {
  return (
    <View style={[styles.field, style]}>
      {label ? <Text style={styles.label}>{label}</Text> : null}
      <TextInput
        {...props}
        editable={editable}
        accessibilityLabel={accessibilityLabel ?? label}
        accessibilityState={{ disabled: !editable }}
        placeholderTextColor={colors.muted}
        style={[styles.input, error && styles.invalid, !editable && styles.disabled, inputStyle]}
      />
      <HelpText>{help}</HelpText>
      <ErrorText>{error}</ErrorText>
    </View>
  );
}

export function Chips({ label, options, value, onChange, disabled = false }) {
  return (
    <View style={styles.field}>
      {label ? <Text style={styles.label}>{label}</Text> : null}
      <View style={styles.chips} accessibilityRole="radiogroup" accessibilityLabel={label}>
        {options.map((option) => {
          const selected = option.value === value;
          const unavailable = disabled || Boolean(option.disabled);
          return (
            <Pressable
              key={option.value}
              accessibilityRole="radio"
              accessibilityState={{ checked: selected, disabled: unavailable }}
              disabled={unavailable}
              onPress={() => onChange(option.value)}
              style={({ pressed }) => [
                styles.chip,
                selected && styles.selected,
                (pressed || unavailable) && styles.disabled,
              ]}
            >
              <Text style={styles.chipText}>{selected ? "? " : ""}{option.label}</Text>
            </Pressable>
          );
        })}
      </View>
    </View>
  );
}

export function ErrorText({ children }) {
  return children ? (
    <Text accessibilityRole="alert" accessibilityLiveRegion="polite" style={styles.error}>
      {children}
    </Text>
  ) : null;
}

export function HelpText({ children }) {
  return children ? <Text style={styles.help}>{children}</Text> : null;
}

export function Button({ title, onPress, kind = "primary", disabled = false, icon }) {
  const filled = kind === "primary" || kind === "danger";
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={title}
      accessibilityState={{ disabled }}
      disabled={disabled}
      onPress={onPress}
      style={({ pressed }) => [styles.button, styles[kind], (pressed || disabled) && styles.disabled]}
    >
      {icon}
      <Text style={[styles.buttonText, filled && styles.filledText]}>{title}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  field: { marginBottom: spacing.medium },
  label: { fontWeight: "700", color: colors.ink, marginBottom: 6 },
  input: {
    minHeight: touchTarget,
    borderWidth: 1,
    borderColor: colors.controlBorder,
    borderRadius: 12,
    backgroundColor: colors.paper,
    paddingHorizontal: 12,
    color: colors.ink,
    fontSize: 16,
  },
  invalid: { borderColor: colors.red, borderWidth: 2 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: spacing.small },
  chip: {
    minHeight: touchTarget,
    justifyContent: "center",
    paddingHorizontal: 12,
    borderRadius: 11,
    borderWidth: 1,
    borderColor: colors.controlBorder,
    backgroundColor: colors.paper,
  },
  selected: { backgroundColor: colors.greenPale, borderColor: colors.green, borderWidth: 2 },
  chipText: { color: colors.ink, fontWeight: "600" },
  error: { color: colors.red, marginTop: 6 },
  help: { color: colors.muted, marginTop: 6 },
  button: {
    minHeight: touchTarget,
    borderRadius: 13,
    paddingHorizontal: 12,
    paddingVertical: 8,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: spacing.small,
  },
  primary: { backgroundColor: colors.green },
  secondary: { backgroundColor: colors.greenPale },
  danger: { backgroundColor: colors.red },
  buttonText: { color: colors.greenDark, fontWeight: "700", fontSize: 16, flexShrink: 1 },
  filledText: { color: colors.paper },
  disabled: { opacity: 0.65 },
});
