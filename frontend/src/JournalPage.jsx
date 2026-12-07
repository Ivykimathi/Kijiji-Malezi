import { useEffect, useState } from "react";
import { api } from "./api.js";

const samples = [
  { title: "The day the kicks got busy", moment_on: "A Tuesday", body: "I stopped what I was doing and just stood in the kitchen." },
  { title: "First morning we both slept", moment_on: "Week six", body: "Not long. Long enough that the tea was still warm." }
];

export default function JournalPage({ user, onUpgrade }) {
  const plus = user.plan === "plus";
  const [entries, setEntries] = useState([]);
  const [error, setError] = useState("");
  const [open, setOpen] = useState(false);

  useEffect(() => {
    if (!plus) return undefined;
    let current = true;
    api.journal().then((data) => {
      if (current) setEntries(data);
    }).catch((loadError) => {
      if (current) setError(loadError.message);
    });
    return () => { current = false; };
  }, [plus]);

  async function addEntry(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    try {
      setError("");
      const entry = await api.addJournal({
        title: String(data.get("title") || ""),
        body: String(data.get("body") || ""),
        moment_on: String(data.get("moment_on") || "")
      });
      setEntries((current) => [entry, ...current.filter((item) => item.id !== entry.id)]);
      form.reset();
      setOpen(false);
    } catch (saveError) {
      setError(saveError.message);
    }
  }

  async function removeEntry(entryId) {
    try {
      await api.deleteJournal(entryId);
      setEntries((current) => current.filter((entry) => entry.id !== entryId));
    } catch (removeError) {
      setError(removeError.message);
    }
  }

  if (!plus) {
    return (
      <section className="journal">
        <header className="page-intro">
          <div>
            <p className="kicker">Your journal</p>
            <h1>A place for the days you will want back.</h1>
            <p>First kicks, a hard night, the morning the tea stayed warm. Mama Plus keeps this just for you. It is not posted to a circle.</p>
          </div>
        </header>
        <div className="journal-locked">
          {samples.map((entry) => (
            <article key={entry.title}>
              <small>{entry.moment_on}</small>
              <h2>{entry.title}</h2>
              <p>{entry.body}</p>
            </article>
          ))}
          <div className="journal-lock-note">
            <h2>These are samples.</h2>
            <p>Your own moments stay on your account. Only you can read them.</p>
            <button className="button button-dark" type="button" onClick={onUpgrade}>Keep a journal with Mama Plus</button>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="journal">
      <header className="page-intro">
        <div>
          <p className="kicker">Your journal</p>
          <h1>The days worth keeping.</h1>
          <p>Only you can read this. It does not go into a circle.</p>
        </div>
        <button className="button button-dark" type="button" onClick={() => setOpen((value) => !value)}>
          {open ? "Close" : "Add a moment"}
        </button>
      </header>
      {error && <div className="inline-alert" role="alert">{error}</div>}
      {open && (
        <form className="journal-form" onSubmit={addEntry}>
          <label>
            What happened
            <input name="title" maxLength={80} placeholder="She held her head up" required />
          </label>
          <label>
            The day
            <input name="moment_on" type="date" required />
          </label>
          <label>
            A few lines
            <textarea name="body" rows="4" maxLength={800} placeholder="Write it the way you would tell a friend." required />
          </label>
          <button className="button button-dark" type="submit">Save this moment</button>
        </form>
      )}
      {entries.length === 0 ? (
        <div className="empty-panel">
          <h2>Nothing written yet.</h2>
          <p>One line is enough. The ordinary days are the ones that disappear first.</p>
        </div>
      ) : (
        <ol className="journal-list">
          {entries.map((entry) => (
            <li key={entry.id}>
              <time dateTime={entry.moment_on}>{entry.moment_on}</time>
              <div>
                <h2>{entry.title}</h2>
                <p>{entry.body}</p>
                <button className="text-link" type="button" onClick={() => removeEntry(entry.id)}>Remove</button>
              </div>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
