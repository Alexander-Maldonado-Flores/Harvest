// Design tokens from the Figma Make prototype (its src/index.css).
export const colors = {
  green: "#2f713a",
  greenDark: "#20562a",
  greenPale: "#e5f0df",
  ink: "#1d241d",
  muted: "#626b62",
  controlBorder: "#777e72",
  line: "#dedfd8",
  paper: "#fffefb",
  background: "#f7f5ef",
  clay: "#9a5a3c",
  red: "#a83f35",
  track: "#e4e5df",
  payoff: "#8b6547",
};

export const cardStyle = {
  backgroundColor: colors.paper,
  borderRadius: 18,
  borderWidth: 1,
  borderColor: colors.line,
  shadowColor: "#2e372a",
  shadowOpacity: 0.06,
  shadowRadius: 9,
  shadowOffset: { width: 0, height: 3 },
  elevation: 1,
};

export const serif = "serif"; // prototype uses Georgia italics for taglines

export const spacing = { small: 8, medium: 16, large: 24 };
export const touchTarget = 48;
