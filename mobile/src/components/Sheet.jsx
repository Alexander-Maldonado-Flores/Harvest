import { KeyboardAvoidingView, Modal, Platform, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";
import { colors, spacing, touchTarget } from "../constants/theme";

export default function Sheet({ title, close, children }) {
  return (
    <Modal visible transparent animationType="slide" onRequestClose={close}>
      <SafeAreaProvider>
        <KeyboardAvoidingView behavior={Platform.OS === "ios" ? "padding" : "height"} style={styles.overlay}>
          <Pressable style={StyleSheet.absoluteFill} onPress={close} accessible={false} />
          <SafeAreaView style={styles.area}>
            <View style={styles.sheet} accessibilityViewIsModal>
              <View style={styles.header}>
                <Text accessibilityRole="header" style={styles.title}>{title}</Text>
                <Pressable accessibilityRole="button" accessibilityLabel="Close" onPress={close} style={styles.close}>
                  <Ionicons name="close" size={24} color={colors.ink} />
                </Pressable>
              </View>
              <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={styles.content}>
                {children}
              </ScrollView>
            </View>
          </SafeAreaView>
        </KeyboardAvoidingView>
      </SafeAreaProvider>
    </Modal>
  );
}

const styles = StyleSheet.create({
  overlay: { flex: 1, justifyContent: "flex-end", backgroundColor: "rgba(20,28,20,0.45)" },
  area: { maxHeight: "90%", backgroundColor: colors.background, borderTopLeftRadius: 24, borderTopRightRadius: 24 },
  sheet: { flexShrink: 1, paddingHorizontal: spacing.medium },
  header: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: spacing.small },
  title: { flexShrink: 1, fontSize: 20, fontWeight: "800", color: colors.ink },
  close: { minWidth: touchTarget, minHeight: touchTarget, alignItems: "center", justifyContent: "center" },
  content: { paddingBottom: spacing.large },
});
