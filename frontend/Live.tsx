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
import { client, loadEvents, ApiError } from "./api";
import type { Session, Club, CampusEvent, RSVP, OrganizerApplication } from "./events";
import Account from "./Account";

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
  const [session, setSession] = useState<Session>();
  return (
    <Workspace
      key={session?.user.id || 0}
      session={session}
      change={setSession}
    />
  );
}
function Workspace({
  session,
  change,
}: {
  session?: Session;
  change: (value?: Session) => void;
}) {
  const user = session?.user,
  uid = user?.id || 0,
  host = user?.role === "organizer",
  admin = user?.role === "admin",
  student = user?.role === "student",
  canManage = host || admin;

  const request = client(session?.access_token);
  const [events, setEvents] = useState<CampusEvent[]>([]),
    [clubs, setClubs] = useState<Club[]>([]),
    [rows, setRows] = useState<RSVP[]>([]),
    [organizerApplications, setOrganizerApplications] =
    useState<OrganizerApplication[]>([]);
  const [reviewUnavailable, setReviewUnavailable] = useState(false);
  const [page, go] = useState("Discover"),
    [id, pick] = useState(0);
  const [attendees, setAttendees] = useState<string[]>([]),
    [suggestions, suggest] = useState<number[]>([]),
    [question, askAI] = useState(""),
    [answer, reply] = useState("");
  const [loaded, ready] = useState(false);
  const [q, search] = useState(""),
    [cat, category] = useState("All"),
    [cid, club] = useState(0),
    [when, filter] = useState("");
  const [message, note] = useState(""),
    [busy, wait] = useState(false),
    [confirm, ask] = useState(false);
  const [form, edit] = useState(blank),
    [editing, setEditing] = useState(false),
    [clubName, setClub] = useState("");
  const [newClubName, setNewClubName] = useState("");
  const [editingClubId, setEditingClubId] = useState<number | null>(null);
  const [clubDescription, setClubDescription] = useState("");
  const active = events.find((e) => e.id === id);
  const ticket = (e: CampusEvent) =>
    rows.find(
      (r) =>
        r.user_id === uid && r.event_id === e.id && r.status === "confirmed",
    );
  const count = (e: CampusEvent) => e.confirmed_count ?? 0;
  const seats = (e: CampusEvent) => Math.max(0, e.capacity - count(e));
  const group = (e: CampusEvent) =>
    clubs.find((c) => c.id === e.club_id)?.name || "Campus";
  function navigate(p: string) {
    go(p);
    pick(0);
    ask(false);
    note("");
  }
  async function refresh() {
    const [all, c, r, applications] = await Promise.all([
      loadEvents(request),
      request<Club[]>("/clubs/"),
      student ? request<RSVP[]>("/rsvps/users/" + uid) : Promise.resolve([]),
      admin
        ? request<OrganizerApplication[]>("/users/organizer-applications")
            .catch((err) => {
              if (err instanceof ApiError && [404, 405, 422].includes(err.status)) return null;
              throw err;
            })
        : Promise.resolve([]),
    ]);

    if (
      !Array.isArray(c) ||
      !Array.isArray(r) ||
      (applications !== null && !Array.isArray(applications))
    ) {
      throw Error("Invalid data from server.");
    }

    if (id && !all.some((e) => e.id === id)) pick(0);

    setEvents(all);
    setClubs(c);
    setRows(r);
    setReviewUnavailable(applications === null);
    setOrganizerApplications(applications ?? []);

    ready(true);

    if (page === "Manage" && id && all.some((e) => e.id === id))
      await attendeesFor(id);
  }

  async function attendeesFor(eventId: number) {
    const list = await request<(RSVP & { name?: string })[]>(
      "/rsvps/events/" + eventId + "/registrations",
    );

    setAttendees(
      list
        .filter((r) => r.status === "confirmed")
        .map((r) => r.name || "Student #" + r.user_id),
    );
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
      if (err instanceof ApiError && err.status === 401) {
        change();
        return;
      }
      if (err instanceof ApiError && err.status === 409) {
        try {
          await refresh();
        } catch {}
      }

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
      (active && +form.capacity < count(active))
    )
      throw Error("Check seat capacity against existing bookings.");
    if (
      form.title.length > 200 ||
      form.category.length > 50 ||
      form.location.length > 255
    )
      throw Error(
        "Use up to 200 characters for the title, 50 for category and 255 for location.",
      );
    const data = {
      ...form,
      capacity: +form.capacity,
      date: d.toISOString(),
      club_id: Number(form.club_id) || null,
    };
    if (editing) await request("/events/" + id, "PATCH", data);
    else await request("/events/", "POST", data);
    navigate("Manage");
  }
  const list = events.filter((e) =>
    page === "Manage" ? admin || (host && e.organizer_id === uid)
      : (!e.status || e.status === "approved") &&
        Date.parse(e.date) > Date.now() &&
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
    ...(student ? ["Schedule", "For you"] : []),
    "Clubs",
    ...(admin ? ["Review"] : []),
    ...(canManage ? ["Manage"] : []),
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
          disabled={busy}
          style={{ flexShrink: 1 }}
          hitSlop={8}
          accessibilityRole="button"
          onPress={() => navigate("Account")}
        >
          <Text numberOfLines={1} style={s.meta}>
            {user
              ? user.name.toLowerCase() === user.role
                ? user.name + " account"
                : user.name + " · " + user.role
              : "Sign in"}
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
        {page === "Account" ? (
          <Account
            user={user}
            onLogin={change}
            onLogout={() => change()}
          />
        ) : page === "Review" && admin ? (
          <>
            {title("Review submissions")}
            {reviewUnavailable && (
              <Text style={s.body}>Organizer review is unavailable on this server.</Text>
            )}
            {!reviewUnavailable && !events.some((e) => e.status === "pending") &&
              !clubs.some((c) => c.status === "pending") &&
              organizerApplications.length === 0 && (
                <Text style={s.body}>No pending submissions.</Text>
              )}
              {organizerApplications.length > 0 && (
                <>
                  {heading("Organizer applications")}

                  {organizerApplications.map((application) => (
                    <View key={application.id} style={{ gap: 10 }}>
                      {heading(application.name)}

                      <Text style={s.body}>{application.email}</Text>

                      <Text style={s.meta}>Pending organizer application</Text>

                      <View style={s.row}>
                        {button(
                          "Approve",
                          () =>
                            run(async () => {
                              await request(
                                "/users/organizer-applications/" + application.id,
                                "PATCH",
                                { decision: "approved" }
                              );
                            }, "Organizer application approved."),
                          true
                        )}

                        {button(
                          "Reject",
                          () =>
                            run(async () => {
                              await request(
                                "/users/organizer-applications/" + application.id,
                                "PATCH",
                                { decision: "rejected" }
                              );
                            }, "Organizer application rejected."),
                          false,
                          true
                        )}
                      </View>
                    </View>
                  ))}
                </>
              )}
            {[
              ...clubs
                .filter((c) => c.status === "pending")
                .map((c) => ({
                  kind: "clubs",
                  id: c.id,
                  label: c.name,
                  info: c.description || "Campus club",
                })),
              ...events
                .filter((e) => e.status === "pending")
                .map((e) => ({
                  kind: "events",
                  id: e.id,
                  label: e.title,
                  info:
                    date(e.date) + " · " + e.location + " · " + e.description,
                })),
            ].map((item) => (
              <View key={item.kind + item.id} style={{ gap: 10 }}>
                <Text style={s.meta}>
                  {item.kind === "events" ? "Event" : "Club"}
                </Text>
                {heading(item.label)}
                <Text style={s.body}>{item.info}</Text>
                <View style={s.row}>
                  {["Approve", "Reject"].map((action) =>
                    button(
                      action,
                      () =>
                        run(async () => {
                          await request(
                            "/admin/" + item.kind + "/" + item.id,
                            "PATCH",
                            {
                              status:
                                action === "Approve" ? "approved" : "rejected",
                            },
                          );
                        }, "Decision saved."),
                      action === "Approve",
                      action === "Reject",
                    ),
                  )}
                </View>
              </View>
            ))}
          </>
        ) : page === "Clubs" ? (
          <>
            {title("Campus clubs")}
            {!clubs.length && <Text style={s.body}>No clubs to show yet.</Text>}
            {clubs.map((c) => (
              <View key={c.id} style={{ gap: 8 }}>
                {heading(c.name)}
                {!!c.description && <Text style={s.body}>{c.description}</Text>}
                {(admin || (host && c.owner_id === uid)) && (
                  <>
                    {button("Edit club", () => {
                      setEditingClubId(c.id);
                      setClub(c.name);
                      setClubDescription(c.description || "");
                    })}
                    {button(
                      "Delete club",
                      () =>
                        run(async () => {
                          await request("/clubs/" + c.id, "DELETE");
                          if (editingClubId === c.id) {
                            setEditingClubId(null);
                            setClub("");
                            setClubDescription("");
                          }
                        }, "Club deleted."),
                      false,
                      true
                    )}
                  </>
                )}
                {student && typeof c.followed === "boolean" &&
                  button(
                    c.followed ? "Unfollow" : "Follow",
                    () =>
                      run(
                        async () => {
                          await request(
                            "/clubs/" + c.id + "/follow",
                            c.followed ? "DELETE" : "POST",
                          );
                        },
                        c.followed
                          ? "Unfollowed."
                          : "Following " + c.name + ".",
                      ),
                    !c.followed,
                  )}
                {editingClubId === c.id && (
                  <>
                    {heading("Edit club")}

                    {field("Club name", clubName, setClub)}

                    {field(
                      "Club description",
                      clubDescription,
                      setClubDescription
                    )}

                    {button("Save changes", () =>
                      run(async () => {
                        if (!clubName.trim())
                          throw Error("Club name is required.");

                        await request(
                          "/clubs/" + editingClubId,
                          "PUT",
                          {
                            name: clubName.trim(),
                            description: clubDescription.trim() || null
                          }
                        );

                        setEditingClubId(null);
                        setClub("");
                        setClubDescription("");
                      }, "Club updated.")
                    , true)}

                    {button("Cancel", () => {
                      setEditingClubId(null);
                      setClub("");
                      setClubDescription("");
                    })}
                  </>
                )}
                {host && c.owner_id === uid && (
                  <Text style={s.meta}>{c.status}</Text>
                )}
                {(!c.status || c.status === "approved") &&
                  button("View events", () => {
                    search("");
                    category("All");
                    filter("");
                    club(c.id);
                    showFilters(true);
                    navigate("Discover");
                  })}
              </View>
            ))}
          </>
        ) : page === "For you" && student ? (
          <>
            {title("For you")}
            {heading("Based on your RSVPs")}
            {button(
              "Find recommendations",
              () =>
                run(async () => {
                  suggest([]);
                  const picks = await request<CampusEvent[]>("/ai/recommendations/" + uid);
                  if (!Array.isArray(picks))
                    throw Error(
                      "Recommendations unavailable. Browse Discover instead.",
                    );
                  const valid = events.filter(
                    (e) =>
                      picks.some((pick) => pick.id === e.id) &&
                      !ticket(e) &&
                      seats(e) > 0 &&
                      Date.parse(e.date) > Date.now(),
                  );
                  suggest(valid.map((e) => e.id));
                  if (!valid.length)
                    throw Error(
                      "No new matches yet. Browse Discover for upcoming events.",
                    );
                }),
              true,
            )}
            {events
              .filter(
                (e) => suggestions.includes(e.id) && !ticket(e) && seats(e) > 0,
              )
              .map((e) =>
                button(e.title, () => {
                  navigate("Discover");
                  pick(e.id);
                }),
              )}
            {heading("Ask about events")}
            {field("What is happening this week?", question, askAI)}
            {button(
              "Ask assistant",
              () =>
                run(async () => {
                  reply("");
                  if (!question.trim() || question.length > 500)
                    throw Error("Enter a question up to 500 characters.");
                  const data = await request<{ answer: string }>(
                    "/ai/chat",
                    "POST",
                    { question: question.trim() },
                  );
                  if (
                    typeof data.answer !== "string" ||
                    !data.answer.trim() ||
                    data.answer.length > 4000
                  )
                    throw Error(
                      "No answer available. Browse Discover instead.",
                    );
                  reply(data.answer);
                }),
              true,
            )}
            {!!answer && <Text style={s.body}>{answer}</Text>}
          </>
        ) : page === "Event editor" && canManage ? (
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
                  (c) =>
                    (c.owner_id === uid &&
                      (!c.status || c.status === "approved")) ||
                    String(c.id) === form.club_id,
                )
                .map((c) =>
                  button(
                    c.name,
                    () => edit({ ...form, club_id: String(c.id) }),
                    form.club_id === String(c.id),
                  ),
                ),
            ])}
            {button(
              "Save event",
              () => run(save, "Event saved. Check its review status."),
              true,
            )}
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
              {active.confirmed_count == null
                ? "Capacity: " + active.capacity
                : count(active) + " of " + active.capacity + " seats reserved"}
            </Text>
            {page === "Manage" && (admin || (host && active.organizer_id === uid)) ? (
              <>
                {heading("Attendees")}
                {!attendees.length && (
                  <Text style={s.body}>No confirmed attendees.</Text>
                )}
                {attendees.map((name, i) => (
                  <Text key={i} style={s.body}>
                    {name}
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
              button("Sign in to reserve", () => navigate("Account"), true)
            ) : !student ? null : ticket(active) ? (
              button("Cancel RSVP", () =>
                run(async () => {
                  const result = await request<RSVP>(
                    "/rsvps/" + ticket(active)!.id,
                    "DELETE",
                  );
                  if (
                    result.status !== "cancelled" ||
                    result.id !== ticket(active)!.id
                  )
                    throw Error("Cancellation unconfirmed. Refresh to check.");
                }, "Reservation cancelled."),
              )
            ) : seats(active) ? (
              button(
                "Reserve a seat",
                () =>
                  run(async () => {
                    const result = await request<RSVP>(
                      "/rsvps/events/" + id,
                      "POST",
                      { user_id: uid },
                    );
                    if (
                      !result?.id ||
                      result.status !== "confirmed" ||
                      result.user_id !== uid ||
                      result.event_id !== id
                    )
                      throw Error("Booking unconfirmed. Refresh to check.");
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
              canManage &&
              button("Create event", () => start(), true)}
            {loaded && !busy && !list.length && (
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
                    setAttendees([]);
                    pick(e.id);
                    note("");
                    if (page === "Manage") run(() => attendeesFor(e.id));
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
                          {page === "Manage" && e.status
                            ? e.status + " · "
                            : ""}{" "}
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
            {page === "Manage" && canManage && (
              <>
                {heading("Create a club")}
                {field("Club name", newClubName, setClub)}
                {button("Save club", () =>
                  run(async () => {
                    if (!newClubName.trim() || newClubName.trim().length > 100)
                      throw Error("Enter a club name up to 100 characters.");
                    await request("/clubs/", "POST", {
                      name: newClubName.trim(),
                    });
                    setNewClubName("");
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
