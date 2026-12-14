import React, { useState, useEffect } from "react";
import {
  View,
  Text,
  TextInput,
  ScrollView,
  Pressable,
  Image,
  StyleSheet,
  ActivityIndicator,
  Keyboard,
} from "react-native";
import { api, CampusEvent, RSVP } from "./events";
type User = { id: number; name: string; role: string };
type Club = { id: number; name: string; owner_id: number };
const navy = "#173E56",
  sea = "#006D74",
  blue = "#336178",
  mist = "#E1F2F6";
const art = require("./assets/ada-campus.jpg");
const date = (d: string) =>
  new Date(d).toLocaleDateString("en-GB", { day: "numeric", month: "short" });
const time = (d: string) =>
  new Date(d).toLocaleTimeString("en-GB", {
    hour: "2-digit",
    minute: "2-digit",
  });
const local = (d: Date) =>
  new Date(+d - d.getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 16)
    .replace("T", " ");
async function request<T>(
  path: string,
  method = "GET",
  data?: unknown,
): Promise<T> {
  const abort = new AbortController(),
    timer = setTimeout(() => abort.abort(), 12000);
  try {
    const response = await fetch(api + path, {
      method,
      signal: abort.signal,
      headers: data ? { "Content-Type": "application/json" } : {},
      body: data ? JSON.stringify(data) : undefined,
    });
    if (response.status === 204) return undefined as T;
    const result = await response.json();
    if (!response.ok)
      throw Error(
        typeof result.detail === "string"
          ? result.detail
          : result.detail?.[0]?.msg || "Please check the form.",
      );
    return result;
  } finally {
    clearTimeout(timer);
  }
}
const blank = () => ({
  title: "",
  category: "",
  location: "",
  description: "",
  capacity: "30",
  date: local(new Date(Date.now() + 86400000)),
  club_id: "",
});
export default function Live() {
  const [events, setEvents] = useState<CampusEvent[]>([]),
    [users, setUsers] = useState<User[]>([]),
    [clubs, setClubs] = useState<Club[]>([]),
    [rows, setRows] = useState<RSVP[]>([]);
  const [uid, select] = useState(0),
    [page, go] = useState("Discover"),
    [id, pick] = useState(0);
  const [q, search] = useState(""),
    [cat, category] = useState("All"),
    [cid, club] = useState(0),
    [when, filter] = useState("");
  const [message, note] = useState(""),
    [busy, wait] = useState(false),
    [confirm, ask] = useState(false);
  const [form, edit] = useState(blank),
    [editing, setEditing] = useState(false),
    [name, setName] = useState(""),
    [email, setEmail] = useState(""),
    [password, setPass] = useState(""),
    [clubName, setClub] = useState("");
  const user = users.find((u) => u.id === uid),
    host = user?.role === "organizer" || user?.role === "admin";
  const active = events.find((e) => e.id === id);
  const ticket = (e: CampusEvent) =>
    rows.find(
      (r) =>
        r.user_id === uid && r.event_id === e.id && r.status === "confirmed",
    );
  const reservations = (e: CampusEvent) =>
    rows.filter((r) => r.event_id === e.id && r.status === "confirmed");
  const seats = (e: CampusEvent) =>
    Math.max(0, e.capacity - reservations(e).length);
  const group = (e: CampusEvent) =>
    clubs.find((c) => c.id === e.club_id)?.name || "Campus";
  function navigate(p: string) {
    go(p);
    pick(0);
    ask(false);
    note("");
    setPass("");
  }
  async function refresh() {
    const [u, c, r] = await Promise.all([
      request<User[]>("/users/"),
      request<Club[]>("/clubs/"),
      request<RSVP[]>("/rsvps/"),
    ]);
    const all: CampusEvent[] = [];
    while (true) {
      const batch = await request<CampusEvent[]>(
        "/events/?skip=" + all.length + "&limit=100",
      );
      all.push(
        ...batch.map((e) => ({
          ...e,
          date:
            api === "/api" && !/[Zz]|[+-]\d\d:\d\d$/.test(e.date)
              ? e.date + "Z"
              : e.date,
        })),
      );
      if (batch.length < 100) break;
    }
    setUsers(u);
    setClubs(c);
    setRows(r);
    setEvents(all);
  }
  async function run(action: () => Promise<void>, success = "") {
    if (busy) return;
    wait(true);
    note("");
    Keyboard.dismiss();
    let saved = false;
    try {
      await action();
      saved = true;
      await refresh();
      note(success);
    } catch (err) {
      note(
        saved && success
          ? "Saved. Refresh to see the latest data."
          : err instanceof Error
            ? err.message
            : "Cannot reach the API. Try refreshing.",
      );
    } finally {
      wait(false);
    }
  }
  const reload = () => run(async () => {});
  useEffect(() => {
    reload();
  }, []);
  function button(label: string, fn: () => void, on = false, danger = false) {
    return (
      <Pressable
        key={label}
        accessibilityRole="button"
        disabled={busy}
        onPress={fn}
        style={({ pressed }) => [
          s.btn,
          {
            opacity: pressed ? 0.7 : 1,
            backgroundColor: danger ? "#FDECEB" : on ? navy : mist,
          },
        ]}
      >
        <Text
          style={{
            fontWeight: "700",
            color: danger ? "#A32C30" : on ? "white" : navy,
          }}
        >
          {label}
        </Text>
      </Pressable>
    );
  }
  function field(
    label: string,
    value: string,
    update: (v: string) => void,
    secret = false,
  ) {
    return (
      <TextInput
        key={label}
        accessibilityLabel={label}
        placeholder={label}
        placeholderTextColor="#486475"
        style={s.input}
        secureTextEntry={secret}
        autoCapitalize="none"
        value={value}
        onChangeText={update}
      />
    );
  }
  function start(e?: CampusEvent) {
    edit(
      e
        ? {
            title: e.title,
            description: e.description,
            category: e.category,
            location: e.location,
            date: local(new Date(e.date)),
            capacity: String(e.capacity),
            club_id: String(e.club_id || ""),
          }
        : blank(),
    );
    setEditing(!!e);
    go("Event editor");
    note("");
    ask(false);
  }
  async function save() {
    const d = new Date(form.date.replace(" ", "T"));
    if (
      !form.title.trim() ||
      !form.description.trim() ||
      !form.location.trim() ||
      !form.category.trim()
    )
      throw Error("Complete every event field.");
    if (!Number.isFinite(+d) || local(d) !== form.date || +d <= Date.now())
      throw Error("Choose a future date in YYYY-MM-DD HH:mm format.");
    if (
      !Number.isInteger(+form.capacity) ||
      +form.capacity < 1 ||
      (active && +form.capacity < reservations(active).length)
    )
      throw Error("Check seat capacity against existing bookings.");
    const data = {
      ...form,
      capacity: +form.capacity,
      date: d.toISOString(),
      club_id: Number(form.club_id) || null,
    };
    if (editing) await request("/events/" + id, "PATCH", data);
    else await request("/events/", "POST", { ...data, organizer_id: uid });
    navigate("Manage");
  }
  const list = events.filter((e) =>
    page === "Manage"
      ? e.organizer_id === uid
      : Date.parse(e.date) > Date.now() &&
        (page === "Schedule"
          ? !!ticket(e)
          : (cat === "All" || cat === e.category) &&
            (!cid || e.club_id === cid) &&
            local(new Date(e.date)).startsWith(when.trim()) &&
            [
              e.title,
              e.category,
              e.location,
              group(e),
              e.description,
              date(e.date),
            ]
              .join(" ")
              .toLowerCase()
              .includes(q.trim().toLowerCase())),
  );
  const [filters, showFilters] = useState(false);
  const tabs = [
    "Discover",
    ...(user ? ["Schedule"] : []),
    ...(host ? ["Manage"] : []),
    "Profiles",
  ];
  const title = (v: string) => <Text style={s.title}>{v}</Text>;
  const heading = (v: string) => <Text style={s.heading}>{v}</Text>;
  const rail = (items: React.ReactNode[]) => (
    <ScrollView
      horizontal
      showsHorizontalScrollIndicator={false}
      keyboardShouldPersistTaps="handled"
      contentContainerStyle={{ gap: 7 }}
    >
      {items}
    </ScrollView>
  );
  return (
    <View style={s.page}>
      <View style={[s.row, { padding: 18 }]}>
        <Text style={s.logo}>
          Event<Text style={{ color: sea }}>Link</Text>
        </Text>
        <Pressable
          style={{ flexShrink: 1 }}
          accessibilityRole="button"
          hitSlop={8}
          onPress={() => navigate("Profiles")}
        >
          <Text numberOfLines={1} style={s.meta}>
            {user ? "Demo · " + user.name : "Demo profiles"}
          </Text>
        </Pressable>
        {busy ? (
          <ActivityIndicator />
        ) : (
          <Pressable hitSlop={8} accessibilityRole="button" onPress={reload}>
            <Text style={s.meta}>Refresh</Text>
          </Pressable>
        )}
      </View>
      {!!message && (
        <Text accessibilityLiveRegion="polite" style={s.notice}>
          {message}
        </Text>
      )}
      <ScrollView
        key={page + id}
        keyboardShouldPersistTaps="handled"
        contentContainerStyle={s.pad}
      >
        {page === "Profiles" ? (
          <>
            {title("Demo profiles")}
            <Text style={s.body}>
              Use test accounts only. Profile selection does not authenticate
              users.
            </Text>
            {users.map((u) =>
              button(
                u.name + " · " + u.role + " #" + u.id,
                () => {
                  select(u.id);
                  navigate("Discover");
                },
                uid === u.id,
              ),
            )}
            {user &&
              button("Browse as guest", () => {
                select(0);
                navigate("Discover");
              })}
            {heading("Register a test student")}
            {field("Full name", name, setName)}
            {field("Email", email, setEmail)}
            {field("Test password (8+ characters)", password, setPass, true)}
            {button(
              "Register student",
              () =>
                run(async () => {
                  if (!name.trim() || password.length < 8)
                    throw Error(
                      "Enter a name and at least 8 password characters.",
                    );
                  const u = await request<User>("/users/", "POST", {
                    name: name.trim(),
                    email: email.trim(),
                    password,
                  });
                  select(u.id);
                  setName("");
                  setEmail("");
                  navigate("Discover");
                }, "Student registered."),
              true,
            )}
          </>
        ) : page === "Event editor" && host ? (
          <>
            {title(editing ? "Edit event" : "New event")}
            {(
              [
                "title",
                "category",
                "description",
                "location",
                "date",
                "capacity",
              ] as const
            ).map((k) => (
              <View key={k} style={{ gap: 6 }}>
                <Text style={s.meta}>
                  {k === "date"
                    ? "Local date (YYYY-MM-DD HH:mm)"
                    : k[0].toUpperCase() + k.slice(1)}
                </Text>
                {field(k, form[k], (v) => edit({ ...form, [k]: v }))}
              </View>
            ))}
            {rail([
              button(
                "No club",
                () => edit({ ...form, club_id: "" }),
                !form.club_id,
              ),
              ...clubs
                .filter(
                  (c) => c.owner_id === uid || String(c.id) === form.club_id,
                )
                .map((c) =>
                  button(
                    c.name,
                    () => edit({ ...form, club_id: String(c.id) }),
                    form.club_id === String(c.id),
                  ),
                ),
            ])}
            {button("Save event", () => run(save, "Event saved."), true)}
            {button("Cancel", () => navigate("Manage"))}
          </>
        ) : active ? (
          <>
            {button("Back to " + page, () => navigate(page))}
            <Image source={art} style={s.photo} />
            <Text style={s.meta}>
              {group(active)} / {active.category}
            </Text>
            {title(active.title)}
            {heading(
              date(active.date) +
                " at " +
                time(active.date) +
                " · " +
                active.location,
            )}
            <Text style={s.body}>{active.description}</Text>
            <Text style={s.meta}>
              {reservations(active).length} of {active.capacity} seats reserved
            </Text>
            {page === "Manage" && host && active.organizer_id === uid ? (
              <>
                {heading("Attendees")}
                {reservations(active).map((r) => (
                  <Text key={r.id} style={s.body}>
                    {users.find((u) => u.id === r.user_id)?.name || "Student"}
                  </Text>
                ))}
                {button("Edit event", () => start(active), true)}
                {confirm ? (
                  <>
                    {heading("Delete this event and its RSVPs?")}
                    {button(
                      "Confirm deletion",
                      () =>
                        run(async () => {
                          await request("/events/" + active.id, "DELETE");
                          navigate("Manage");
                        }, "Event deleted."),
                      false,
                      true,
                    )}
                    {button("Keep event", () => ask(false))}
                  </>
                ) : (
                  button("Delete event", () => ask(true), false, true)
                )}
              </>
            ) : !user ? (
              button("Choose a test profile", () => navigate("Profiles"), true)
            ) : ticket(active) ? (
              button("Cancel RSVP", () =>
                run(async () => {
                  await request("/rsvps/" + ticket(active)!.id, "DELETE");
                }, "Reservation cancelled."),
              )
            ) : seats(active) ? (
              button(
                "Reserve a seat",
                () =>
                  run(async () => {
                    await request("/rsvps/events/" + id, "POST", {
                      user_id: uid,
                    });
                  }, "Seat reserved. Check your schedule."),
                true,
              )
            ) : (
              heading("This event is full")
            )}
          </>
        ) : (
          <>
            {title(
              page === "Discover"
                ? "Explore campus"
                : page === "Schedule"
                  ? "My schedule"
                  : "My events",
            )}
            {page === "Discover" && (
              <>
                {field("Search events, clubs or locations", q, search)}
                {rail([
                  button(
                    filters ? "Less" : cid || when ? "Filters •" : "Filters",
                    () => showFilters(!filters),
                    filters,
                  ),
                  ...["All", ...new Set(events.map((e) => e.category))].map(
                    (c) => button(c, () => category(c), cat === c),
                  ),
                ])}
                {filters && (
                  <>
                    {rail([
                      button("All clubs", () => club(0), !cid),
                      ...clubs.map((c) =>
                        button(c.name, () => club(c.id), cid === c.id),
                      ),
                    ])}
                    {field("Date filter (YYYY-MM-DD)", when, filter)}
                  </>
                )}
                {!!(q || cid || when || cat !== "All") &&
                  button("Clear filters", () => {
                    search("");
                    category("All");
                    club(0);
                    filter("");
                  })}
              </>
            )}
            {page === "Manage" &&
              host &&
              button("Create event", () => start(), true)}
            {!busy && !list.length && (
              <Text style={s.body}>
                {page === "Schedule"
                  ? "Your upcoming reservations will appear here."
                  : "No matching events."}
              </Text>
            )}
            {list.map((e, i) => (
              <React.Fragment key={e.id}>
                {i === 1 && page === "Discover" && heading("Coming up")}
                <Pressable
                  accessibilityRole="button"
                  disabled={busy}
                  onPress={() => {
                    pick(e.id);
                    note("");
                  }}
                >
                  {i === 0 && page === "Discover" ? (
                    <View
                      style={{
                        backgroundColor: blue,
                        borderRadius: 22,
                        overflow: "hidden",
                      }}
                    >
                      <Image
                        style={[s.photo, { borderRadius: 0 }]}
                        source={art}
                      />
                      <View style={[s.row, { padding: 16 }]}>
                        <View style={{ flex: 1, gap: 5 }}>
                          <Text style={{ color: "#A9F7EB", fontWeight: "700" }}>
                            {date(e.date)} · {time(e.date)} / {e.location}
                          </Text>
                          <Text style={[s.logo, { color: "white" }]}>
                            {e.title}
                          </Text>
                          {(!seats(e) || ticket(e)) && (
                            <Text style={{ color: "white" }}>
                              {ticket(e) ? "Reserved" : "Full"}
                            </Text>
                          )}
                        </View>
                        <Text style={{ fontSize: 25, color: "white" }}>›</Text>
                      </View>
                    </View>
                  ) : (
                    <View
                      style={[
                        s.row,
                        {
                          justifyContent: "flex-start",
                          paddingBottom: 14,
                          borderBottomWidth: 1,
                          borderColor: "#DCECF2",
                        },
                      ]}
                    >
                      <View
                        style={[
                          s.date,
                          {
                            backgroundColor: ["#D8F3F7", "#D5ECFA", "#C8F0EC"][
                              e.id % 3
                            ],
                          },
                        ]}
                      >
                        {heading(date(e.date).split(" ")[0])}
                        <Text style={s.meta}>{date(e.date).split(" ")[1]}</Text>
                      </View>
                      <View style={{ flex: 1, gap: 4 }}>
                        <Text style={s.meta}>
                          {group(e)} ·{" "}
                          {ticket(e)
                            ? "Reserved"
                            : seats(e)
                              ? e.category
                              : "Full"}
                        </Text>
                        {heading(e.title)}
                        <Text style={s.body}>
                          {time(e.date)} · {e.location}
                        </Text>
                      </View>
                    </View>
                  )}
                </Pressable>
              </React.Fragment>
            ))}
            {page === "Manage" && host && (
              <>
                {heading("Create a club")}
                {field("Club name", clubName, setClub)}
                {button("Save club", () =>
                  run(async () => {
                    if (!clubName.trim()) throw Error("Enter a club name.");
                    await request("/clubs/", "POST", {
                      name: clubName.trim(),
                      owner_id: uid,
                    });
                    setClub("");
                  }, "Club created."),
                )}
              </>
            )}
          </>
        )}
      </ScrollView>
      <View style={{ padding: 10, borderTopWidth: 1, borderColor: "#CDE5EA" }}>
        {rail(tabs.map((t) => button(t, () => navigate(t), page === t)))}
      </View>
    </View>
  );
}
const s = StyleSheet.create({
  page: {
    flex: 1,
    backgroundColor: "#F8FCFD",
    maxWidth: 650,
    width: "100%",
    alignSelf: "center",
  },
  row: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    gap: 10,
  },
  pad: { paddingHorizontal: 18, paddingBottom: 30, gap: 16 },
  title: { fontSize: 32, fontWeight: "800", letterSpacing: -1, color: navy },
  logo: { fontSize: 24, fontWeight: "900", letterSpacing: -1, color: navy },
  heading: { fontSize: 18, fontWeight: "700", color: navy },
  meta: { fontSize: 13, fontWeight: "700", color: sea },
  body: { color: "#486475", fontSize: 16, lineHeight: 23 },
  photo: { width: "100%", height: 168, borderRadius: 20 },
  date: {
    width: 58,
    height: 66,
    borderRadius: 15,
    alignItems: "center",
    justifyContent: "center",
  },
  input: {
    height: 50,
    paddingHorizontal: 16,
    borderRadius: 16,
    borderColor: "#CADFE8",
    borderWidth: 1,
    backgroundColor: "white",
    color: navy,
    fontSize: 16,
  },
  notice: {
    backgroundColor: mist,
    padding: 12,
    fontWeight: "600",
    color: navy,
  },
  btn: {
    borderRadius: 22,
    minHeight: 44,
    paddingHorizontal: 16,
    justifyContent: "center",
    alignItems: "center",
  },
});
