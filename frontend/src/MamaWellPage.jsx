import { useEffect, useState } from "react";
import { api } from "./api.js";
import ChildGuidance from "./ChildGuidance.jsx";
import "./mamawell.css";

const moods = ["Calm", "Tired", "Heavy", "Hopeful", "Unsteady"];
const rooms = ["feel", "stories", "ask", "experts"];

function todayInput() {
  const date = new Date();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${date.getFullYear()}-${month}-${day}`;
}

function dayKey(date) {
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${date.getFullYear()}-${month}-${day}`;
}

function lastSeven() {
  const start = new Date();
  start.setHours(12, 0, 0, 0);
  return Array.from({ length: 7 }, (_, index) => {
    const date = new Date(start);
    date.setDate(start.getDate() - (6 - index));
    return {
      key: dayKey(date),
      label: new Intl.DateTimeFormat(undefined, { weekday: "short" }).format(date)
    };
  });
}

function formatDay(value) {
  const [year, month, day] = value.split("-").map(Number);
  return new Intl.DateTimeFormat(undefined, {
    weekday: "short",
    month: "short",
    day: "numeric"
  }).format(new Date(year, month - 1, day));
}

function formatWhen(value) {
  return new Intl.DateTimeFormat(undefined, {
    weekday: "short",
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit"
  }).format(new Date(value));
}

function hostStatus(session) {
  return session.verified ? "Care desk confirmed" : "Not confirmed yet";
}

function replyStatus(session) {
  return session.verified ? "Confirmed host" : "Host · not confirmed yet";
}

export default function MamaWellPage({ user, section = "feel", onUpgrade = () => {}, onUser = () => {}, onOpenResources = () => {} }) {
  const room = rooms.includes(section) ? section : "feel";
  const [mood, setMood] = useState("Calm");
  const [note, setNote] = useState("");
  const [recordedOn, setRecordedOn] = useState(todayInput);
  const [history, setHistory] = useState({ entries: [], counts: {} });
  const [stories, setStories] = useState([]);
  const [sessions, setSessions] = useState([]);
  const [clinicians, setClinicians] = useState([]);
  const [clinicianDrafts, setClinicianDrafts] = useState({});
  const [storyTitle, setStoryTitle] = useState("");
  const [storyBody, setStoryBody] = useState("");
  const [storyDrafts, setStoryDrafts] = useState({});
  const [questionDrafts, setQuestionDrafts] = useState({});
  const [replyDrafts, setReplyDrafts] = useState({});
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);

  const week = lastSeven();
  const savedDay = history.entries.find((entry) => entry.recorded_on === recordedOn);

  function showDay(day, entries) {
    const match = entries.find((entry) => entry.recorded_on === day);
    setMood(match ? match.mood : "Calm");
    setNote(match ? match.note : "");
  }

  useEffect(() => {
    setNotice("");
    setError("");
  }, [section]);

  useEffect(() => {
    let current = true;
    api.getCheckins().then((data) => {
      if (!current) return;
      setHistory(data);
      showDay(todayInput(), data.entries || []);
    }).catch((loadError) => {
      if (current) setError(loadError.message);
    });
    api.getStories().then((data) => {
      if (current) setStories(data);
    }).catch((loadError) => {
      if (current) setError(loadError.message);
    });
    api.getExpertSessions().then((data) => {
      if (current) setSessions(data);
    }).catch((loadError) => {
      if (current) setError(loadError.message);
    });
    api.getClinicians().then((data) => {
      if (current) setClinicians(data);
    }).catch((loadError) => {
      if (current) setError(loadError.message);
    });
    return () => { current = false; };
  }, [user.id]);

  async function saveCheckin(event) {
    event.preventDefault();
    try {
      setBusy(true);
      setError("");
      await api.addCheckin({ mood, note, recorded_on: recordedOn });
      const data = await api.getCheckins();
      setHistory(data);
      showDay(recordedOn, data.entries || []);
      setNotice(savedDay ? "Updated for that day. Only you can see it." : "Saved for that day. Only you can see it.");
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setBusy(false);
    }
  }

  function chooseDay(day) {
    setRecordedOn(day);
    showDay(day, history.entries);
    setNotice("");
  }

  async function shareStory(event) {
    event.preventDefault();
    if (storyTitle.trim().length < 2 || storyBody.trim().length < 5) {
      setNotice("");
      setError("Give the story a title and a few words about what happened.");
      return;
    }
    try {
      setBusy(true);
      setError("");
      await api.addStory({ title: storyTitle.trim(), body: storyBody.trim() });
      setStoryTitle("");
      setStoryBody("");
      setStories(await api.getStories());
      setNotice("Shared on the story board. Your check-ins stayed private.");
    } catch (shareError) {
      setError(shareError.message);
    } finally {
      setBusy(false);
    }
  }

  async function replyToStory(storyId) {
    const body = (storyDrafts[storyId] || "").trim();
    if (body.length < 2) {
      setNotice("");
      setError("Write a short reply.");
      return;
    }
    try {
      setBusy(true);
      setError("");
      await api.replyStory(storyId, body);
      setStoryDrafts((current) => ({ ...current, [storyId]: "" }));
      setStories(await api.getStories());
      setNotice("Reply posted. It is marked as another mother, not a host.");
    } catch (replyError) {
      setError(replyError.message);
    } finally {
      setBusy(false);
    }
  }

  async function ask(sessionId) {
    const body = (questionDrafts[sessionId] || "").trim();
    if (body.length < 5) {
      setNotice("");
      setError("Write a little more so the host knows what you are asking.");
      return;
    }
    try {
      setBusy(true);
      setError("");
      await api.askExpert(sessionId, body);
      setQuestionDrafts((current) => ({ ...current, [sessionId]: "" }));
      setSessions(await api.getExpertSessions());
      setNotice("Your question is waiting for the host.");
    } catch (askError) {
      setError(askError.message);
    } finally {
      setBusy(false);
    }
  }

  async function reply(questionId) {
    const body = (replyDrafts[questionId] || "").trim();
    if (body.length < 2) {
      setNotice("");
      setError("Write a short reply.");
      return;
    }
    try {
      setBusy(true);
      setError("");
      await api.replyExpert(questionId, body);
      setReplyDrafts((current) => ({ ...current, [questionId]: "" }));
      setSessions(await api.getExpertSessions());
      setNotice("Host reply posted.");
    } catch (replyError) {
      setError(replyError.message);
    } finally {
      setBusy(false);
    }
  }

  async function verify(sessionId) {
    try {
      setBusy(true);
      setError("");
      await api.verifyExpert(sessionId);
      setSessions(await api.getExpertSessions());
      setNotice("Care desk confirmed this host.");
    } catch (verifyError) {
      setError(verifyError.message);
    } finally {
      setBusy(false);
    }
  }

  async function askClinician(clinicianId) {
    const body = (clinicianDrafts[clinicianId] || "").trim();
    if (body.length < 5) {
      setNotice("");
      setError("Write a little more so the clinician knows what you are asking.");
      return;
    }
    try {
      setBusy(true);
      setError("");
      await api.askClinician(clinicianId, body);
      setClinicianDrafts((current) => ({ ...current, [clinicianId]: "" }));
      setClinicians(await api.getClinicians());
      setNotice("Your question is with the care desk, for that clinician.");
    } catch (askError) {
      setError(askError.message);
    } finally {
      setBusy(false);
    }
  }

  async function replyClinician(questionId) {
    const body = (replyDrafts[questionId] || "").trim();
    if (body.length < 2) {
      setNotice("");
      setError("Write a short reply.");
      return;
    }
    try {
      setBusy(true);
      setError("");
      await api.replyClinician(questionId, body);
      setReplyDrafts((current) => ({ ...current, [questionId]: "" }));
      setClinicians(await api.getClinicians());
      setNotice("Clinician reply posted.");
    } catch (replyError) {
      setError(replyError.message);
    } finally {
      setBusy(false);
    }
  }

  async function verifyClinician(clinicianId) {
    try {
      setBusy(true);
      setError("");
      await api.verifyClinician(clinicianId);
      setClinicians(await api.getClinicians());
      setNotice("Care desk confirmed this clinician.");
    } catch (verifyError) {
      setError(verifyError.message);
    } finally {
      setBusy(false);
    }
  }

  const canAnswer = (session) => user.is_moderator || session.host_name.toLowerCase() === user.name.toLowerCase();
  const plus = user.plan === "plus";
  const copy = {
    feel: ["How is today?", "This stays on your account. Other mothers cannot see it. MamaWell does not diagnose or treat any condition."],
    stories: ["Stories from other mothers.", "Stories mothers chose to share. Your check-ins are not here."],
    ask: ["Ask a host.", "A written question for a scheduled session. This stays free. It is not a clinic visit, and it does not diagnose."],
    experts: ["Clinicians in the village.", "Midwives, doctors, and counselors. A featured place is booked by their clinic. The care desk confirms them before the badge changes. Nothing here diagnoses you."]
  }[room];

  return (
    <section className="well-page">
      <header className="page-intro">
        <div>
          <p className="kicker">MamaWell</p>
          <h1>{copy[0]}</h1>
          <p>{copy[1]}</p>
        </div>
      </header>
      {error && <div className="inline-alert" role="alert"><span>{error}</span>{error.includes("Mama Plus") && <button type="button" onClick={onUpgrade}>See Mama Plus</button>}<button type="button" onClick={() => setError("")} aria-label="Dismiss">×</button></div>}
      {notice && <div className="inline-success" role="status">{notice}</div>}

      {room === "feel" && (
        <div className="well-stack">
          <form className="well-card" onSubmit={saveCheckin}>
            <p className="kicker">Only you</p>
            <p>One note for each day. Saving again updates that day.</p>
            <div className="mood-row" role="group" aria-label="How you feel">
              {moods.map((item) => (
                <button key={item} type="button" className={mood === item ? "is-on" : ""} aria-pressed={mood === item} onClick={() => setMood(item)}>{item}</button>
              ))}
            </div>
            <label>
              A line if you want one
              <textarea value={note} onChange={(event) => setNote(event.target.value)} maxLength={500} rows="3" placeholder="Optional. This is not posted." />
            </label>
            <label>
              Day
              <input type="date" value={recordedOn} max={todayInput()} onChange={(event) => chooseDay(event.target.value)} required />
            </label>
            <button className="button button-dark" type="submit" disabled={busy}>
              {busy ? "Saving…" : savedDay ? "Update this day" : "Save this day"}
            </button>
          </form>

          <div className="well-card">
            <p className="kicker">This week</p>
            <div className="week-strip" role="list">
              {week.map((day) => {
                const entry = history.entries.find((item) => item.recorded_on === day.key);
                return (
                  <button
                    key={day.key}
                    type="button"
                    className={`week-day ${day.key === recordedOn ? "is-on" : ""}`}
                    onClick={() => chooseDay(day.key)}
                  >
                    <span>{day.label}</span>
                    <strong>{entry ? entry.mood : "—"}</strong>
                  </button>
                );
              })}
            </div>
          </div>

          {history.entries.length === 0 ? (
            <div className="empty-panel"><h2>Nothing saved yet</h2><p>Pick a feeling above. It stays on your account.</p></div>
          ) : (
            <ul className="checkin-list">
              {history.entries.map((entry) => (
                <li key={entry.id}>
                  <time dateTime={entry.recorded_on}>{formatDay(entry.recorded_on)}</time>
                  <div><strong>{entry.mood}</strong><p>{entry.note || "No note."}</p></div>
                </li>
              ))}
            </ul>
          )}
          {!user.is_moderator && (
            <ChildGuidance user={user} onUser={onUser} onOpenResources={onOpenResources} />
          )}
        </div>
      )}

      {room === "stories" && (
        <div className="well-stack">
          <form className="well-card" onSubmit={shareStory}>
            <p className="kicker">Your story</p>
            <p>Other mothers can read this. It is separate from your private check-ins.</p>
            <label>
              Title
              <input value={storyTitle} onChange={(event) => setStoryTitle(event.target.value)} maxLength={100} required />
            </label>
            <label>
              What you want to share
              <textarea value={storyBody} onChange={(event) => setStoryBody(event.target.value)} maxLength={1200} rows="4" required />
            </label>
            <button className="button button-dark" type="submit" disabled={busy}>{busy ? "Sharing…" : "Share this story"}</button>
          </form>
          <div className="session-list">
            {stories.map((story) => (
              <article className="well-card" key={story.id}>
                <p className="kicker">Mother · {story.author_name}</p>
                <h2>{story.title}</h2>
                <p>{story.body}</p>
                <ul className="question-list">
                  {story.replies.map((reply) => (
                    <li key={reply.id}>
                      <span className="role-label">Mother · {reply.author_name}</span>
                      <p>{reply.body}</p>
                    </li>
                  ))}
                </ul>
                <div className="reply-row">
                  <input
                    value={storyDrafts[story.id] || ""}
                    onChange={(event) => setStoryDrafts((current) => ({ ...current, [story.id]: event.target.value }))}
                    placeholder="Reply as a mother"
                    maxLength={800}
                    aria-label={`Reply to ${story.title}`}
                  />
                  <button className="button button-dark" type="button" onClick={() => replyToStory(story.id)} disabled={busy}>Reply</button>
                </div>
              </article>
            ))}
          </div>
        </div>
      )}

      {room === "ask" && (
        <div className="session-list">
          {sessions.map((session) => (
            <article className="well-card" key={session.id}>
              <div className="session-top">
                <div>
                  <p className="kicker">{formatWhen(session.starts_at)}</p>
                  <h2>{session.title}</h2>
                  <p>{session.topic}</p>
                </div>
                <span className={`credential ${session.verified ? "is-verified" : ""}`}>{hostStatus(session)}</span>
              </div>
              <p className="host-line">{session.host_name} · {session.credential}</p>
              {user.is_moderator && !session.verified && (
                <button className="button button-outline" type="button" onClick={() => verify(session.id)} disabled={busy}>Confirm this host</button>
              )}
              <ul className="question-list">
                {session.questions.map((question) => (
                  <li key={question.id}>
                    <strong>{question.author_name}</strong>
                    <p>{question.body}</p>
                    {question.replies.length === 0 && <p className="waiting">Waiting for the host</p>}
                    {question.replies.map((item) => (
                      <div className="expert-reply" key={item.id}>
                        <span>{replyStatus(session)} · {item.author_name}</span>
                        <p>{item.body}</p>
                      </div>
                    ))}
                    {canAnswer(session) && (
                      <div className="reply-row">
                        <input
                          value={replyDrafts[question.id] || ""}
                          onChange={(event) => setReplyDrafts((current) => ({ ...current, [question.id]: event.target.value }))}
                          placeholder="Host response"
                          maxLength={800}
                          aria-label={`Reply to ${question.author_name}`}
                        />
                        <button className="button button-dark" type="button" onClick={() => reply(question.id)} disabled={busy}>Reply</button>
                      </div>
                    )}
                  </li>
                ))}
              </ul>
              <div className="reply-row">
                <input
                  value={questionDrafts[session.id] || ""}
                  onChange={(event) => setQuestionDrafts((current) => ({ ...current, [session.id]: event.target.value }))}
                  placeholder="Your question for this session"
                  maxLength={500}
                  aria-label={`Question for ${session.title}`}
                />
                <button className="button button-dark" type="button" onClick={() => ask(session.id)} disabled={busy}>Ask</button>
              </div>
            </article>
          ))}
        </div>
      )}

      {room === "experts" && (
        <div className="session-list">
          {clinicians.map((clinician) => (
            <article className="well-card" key={clinician.id}>
              <div className="session-top">
                <div>
                  <p className="kicker">{clinician.role} · {clinician.town}</p>
                  <h2>{clinician.name}</h2>
                  <p>{clinician.topics}</p>
                </div>
                <span className={`credential ${clinician.verified ? "is-verified" : ""}`}>
                  {clinician.verified ? "Care desk confirmed" : "Not confirmed yet"}
                </span>
              </div>
              {clinician.is_featured && <span className="featured-pill">Featured this month</span>}
              <p className="host-line">{clinician.credential}</p>
              {clinician.prep_locked ? (
                <div className="prep-lock">
                  <p>The visit prep note is part of Mama Plus.</p>
                  <button className="button button-outline" type="button" onClick={onUpgrade}>Read it with Mama Plus</button>
                </div>
              ) : (
                <p>{clinician.prep_note}</p>
              )}
              {user.is_moderator && !clinician.verified && (
                <button className="button button-outline" type="button" onClick={() => verifyClinician(clinician.id)} disabled={busy}>Confirm this clinician</button>
              )}
              <ul className="question-list">
                {clinician.questions.map((question) => (
                  <li key={question.id}>
                    <strong>{question.author_name}</strong>
                    <p>{question.body}</p>
                    {question.replies.length === 0 && <p className="waiting">Waiting for the clinician</p>}
                    {question.replies.map((item) => (
                      <div className="expert-reply" key={item.id}>
                        <span>{clinician.verified ? "Confirmed clinician" : "Clinician · not confirmed yet"} · {item.author_name}</span>
                        <p>{item.body}</p>
                      </div>
                    ))}
                    {user.is_moderator && (
                      <div className="reply-row">
                        <input
                          value={replyDrafts[question.id] || ""}
                          onChange={(event) => setReplyDrafts((current) => ({ ...current, [question.id]: event.target.value }))}
                          placeholder="Written reply for this clinician"
                          maxLength={800}
                          aria-label={`Reply for ${clinician.name}`}
                        />
                        <button className="button button-dark" type="button" onClick={() => replyClinician(question.id)} disabled={busy}>Reply</button>
                      </div>
                    )}
                  </li>
                ))}
              </ul>
              {plus ? (
                <div className="reply-row">
                  <input
                    value={clinicianDrafts[clinician.id] || ""}
                    onChange={(event) => setClinicianDrafts((current) => ({ ...current, [clinician.id]: event.target.value }))}
                    placeholder="Your question for this clinician"
                    maxLength={500}
                    aria-label={`Question for ${clinician.name}`}
                  />
                  <button className="button button-dark" type="button" onClick={() => askClinician(clinician.id)} disabled={busy}>Ask</button>
                </div>
              ) : (
                <button className="button button-outline" type="button" onClick={onUpgrade}>Ask with Mama Plus</button>
              )}
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
