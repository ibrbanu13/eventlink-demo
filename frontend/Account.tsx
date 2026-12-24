import React, { useState } from "react";
import { View, Text, TextInput, Pressable, StyleSheet } from "react-native";
import { client, login } from "./api";
import type { Session, User } from "./events";
export default function Account({
  user,
  onLogin,
  onLogout,
}: {
  user?: User;
  onLogin: (s: Session) => void;
  onLogout: () => void;
}) {
  const [register, toggle] = useState(false),
    [accountType, setAccountType] = useState<"student" | "organizer">("student"),
    [name, setName] = useState(""),
    [email, setEmail] = useState(""),
    [password, setPassword] = useState(""),
    [message, note] = useState(""),
    [busy, setBusy] = useState(false);
  async function submit() {
    if (busy) return;
    const mail = email.trim().toLowerCase();
    if (!/^\S+@\S+\.\S+$/.test(mail) || !password)
      return note("Enter a valid email and password.");
    if (register && (!name.trim() || password.length < 8))
      return note("Enter your name and a password with at least 8 characters.");
    setBusy(true);
    note("");
    try {
      if (register) {
        if (accountType === "organizer") {
          const spec = await client()<{
            components?: { schemas?: { UserCreate?: { properties?: Record<string, unknown> } } };
            paths?: Record<string, unknown>;
          }>("/openapi.json");
          if (!spec.components?.schemas?.UserCreate?.properties?.account_type &&
              !spec.paths?.["/users/organizer-applications"])
            throw Error("Organizer applications are unavailable on this server. No account was created.");
        }
        const u = await client()<User>("/users/", "POST", {
          name: name.trim(),
          email: mail,
          password,
          account_type: accountType,
        });
        if (!u?.id) throw Error("The server did not confirm registration.");
        toggle(false);
        setPassword("");
        note(
          accountType === "organizer"
          ? "Organizer application submitted! You can sign in as a student while waiting for admin approval."
          : "Student account created. Sign in to reserve a seat."
        );
      } else onLogin(await login(mail, password));
    } catch (e) {
      note(e instanceof Error ? e.message : "Please try again.");
    } finally {
      setBusy(false);
    }
  }
  const button = (text: string, action: () => void, primary = true) => (
    <Pressable
      accessibilityRole="button"
      disabled={busy}
      onPress={action}
      style={({ pressed }) => [
        s.button,
        {
          backgroundColor: primary ? "#173E56" : "#E1F2F6",
          opacity: pressed || busy ? 0.65 : 1,
        },
      ]}
    >
      <Text style={{ fontWeight: "700", color: primary ? "white" : "#173E56" }}>
        {text}
      </Text>
    </Pressable>
  );
  if (user)
    return (
      <View style={s.stack}>
        <Text style={s.title}>{user.name}</Text>
        <Text style={s.caption}>{user.role}</Text>
        {button("Sign out", onLogout)}
      </View>
    );
  return (
    <View style={s.stack}>
      <Text style={s.title}>
        {register ? "Join EventLink" : "Welcome back"}
      </Text>
      <Text style={s.caption}>
        {register
          ? "Create an account with your university email."
          : "Sign in to access your campus account."}
      </Text>
      {register && (
        <>
          <Text style={s.label}>Full name</Text>
          <TextInput
            style={s.field}
            accessibilityLabel="Full name"
            value={name}
            onChangeText={setName}
            maxLength={100}
          />
          <Text style={s.label}>Account type</Text>

            <View style={s.typeOptions}>
              <Pressable
                onPress={() => setAccountType("student")}
                style={[
                  s.typeOption,
                  accountType === "student" && s.typeSelected,
                ]}
              >
                <Text style={s.typeText}>Student</Text>
              </Pressable>

              <Pressable
                onPress={() => setAccountType("organizer")}
                style={[
                  s.typeOption,
                  accountType === "organizer" && s.typeSelected,
                ]}
              >
                <Text style={s.typeText}>Organizer</Text>
              </Pressable>
            </View>

            <Text style={s.caption}>
              {accountType === "organizer"
                ? "Organizer accounts require admin approval before organizer permissions are granted."
                : "Create a student account to discover events and reserve seats."}
            </Text>
        </>
      )}
      <Text style={s.label}>Email</Text>
      <TextInput
        style={s.field}
        accessibilityLabel="Email"
        autoCapitalize="none"
        keyboardType="email-address"
        value={email}
        autoComplete="email"
        onChangeText={setEmail}
      />
      <Text style={s.label}>Password</Text>
      <TextInput
        style={s.field}
        accessibilityLabel="Password"
        secureTextEntry
        autoCapitalize="none"
        value={password}
        onChangeText={setPassword}
        onSubmitEditing={submit}
      />
      {!!message && (
        <Text accessibilityLiveRegion="polite" style={s.caption}>
          {message}
        </Text>
      )}
      {button(
        busy ? "Please wait…" :
        register
          ? accountType === "organizer"
            ? "Apply as organizer" : "Register student"
         : "Sign in",
        submit,
      )}
      {button(
        register ? "Back to sign in" : "Create new account",
        () => {
          toggle(!register);
          setPassword("");
          note("");
        },
        false,
      )}
    </View>
  );
}
const s = StyleSheet.create({
  stack: { gap: 13 },
  title: { fontSize: 31, fontWeight: "800", color: "#173E56" },
  label: { fontWeight: "700", color: "#006D74" },
  caption: { fontSize: 16, lineHeight: 23, color: "#365B6E" },
  field: {
    height: 50,
    paddingHorizontal: 15,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: "#CADFE8",
    backgroundColor: "white",
    fontSize: 16,
    color: "#173E56",
  },
  button: {
    minHeight: 46,
    alignItems: "center",
    justifyContent: "center",
    borderRadius: 24,
  },
  typeOptions: {
    flexDirection: "row",
    gap: 10,
  },
  typeOption: {
    flex: 1,
    padding: 14,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: "#CADFE8",
    backgroundColor: "white",
    alignItems: "center",
  },
  typeSelected: {
    backgroundColor: "#E1F2F6",
    borderColor: "#173E56",
    borderWidth: 2,
  },
  typeText: {
    color: "#173E56",
    fontWeight: "700",
  },
});
