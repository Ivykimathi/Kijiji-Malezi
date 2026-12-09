import { useEffect, useState } from "react";
import { api } from "./api.js";

const guides = [
  {
    id: "clinic",
    title: "What to take to clinic",
    free: true,
    body: "A notebook with the questions you do not want to forget. The card or booklet you were given. Water, a snack, and a wrap if the room gets cold. Write the answer down before you leave. This is a packing note from other mamas, not a medical list."
  },
  {
    id: "week",
    title: "The first week at home",
    free: false,
    body: "One visitor at a time, and not for long. Ask one person to be in charge of food. A paper note of feeds is enough. Sleep when the baby sleeps is not a rule you have failed. Text one mama in your circle if the evening feels too big."
  },
  {
    id: "pass",
    title: "Passing something on kindly",
    free: false,
    body: "Wash it. Say the size and what is worn. You can give it, or name a throwaway price. Meet in a public place, or use Bolt Send in the pilot. The person receiving the item pays the ride. If you are not sure about a stain or a smell, keep it."
  },
  {
    id: "night",
    title: "A long night",
    free: false,
    body: "Put water where your hand already knows. Keep the light low. You do not have to be interesting at 2am. In the morning, write one line in your journal or in the circle, even if the line is only: we got through it."
  }
];

function formatWhen(value) {
  return new Intl.DateTimeFormat(undefined, {
    weekday: "long",
    month: "long",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit"
  }).format(new Date(value));
}

function todayKey() {
  const date = new Date();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${date.getFullYear()}-${month}-${day}`;
}

function opensIn(hours, minutes) {
  const wholeHours = Number(hours || 0);
  const wholeMinutes = Number(minutes || 0);
  if (wholeHours >= 1) return wholeHours === 1 ? "Opens in 1 hour" : `Opens in ${wholeHours} hours`;
  if (wholeMinutes >= 1) return wholeMinutes === 1 ? "Opens in 1 minute" : `Opens in ${wholeMinutes} minutes`;
  return "Opens soon";
}

export default function HomePage({ user, onOpen, onUpgrade, notices = [], onOpenNotice }) {
  const [home, setHome] = useState(null);
  const [todayMood, setTodayMood] = useState("");
  const [error, setError] = useState("");
  const [openGuide, setOpenGuide] = useState("clinic");

  useEffect(() => {
    let current = true;
    api.home().then((data) => {
      if (current) setHome(data);
    }).catch((loadError) => {
      if (current) setError(loadError.message);
    });
    api.getCheckins().then((data) => {
      if (!current) return;
      const entry = (data.entries || []).find((item) => item.recorded_on === todayKey());
      setTodayMood(entry?.mood || "");
    }).catch(() => {});
    return () => { current = false; };
  }, [user.id, user.plan]);

  const usage = home?.usage || user.usage;
  const circleLimit = usage?.limits?.circles;
  const plus = user.plan === "plus";
  const upcoming = home?.upcoming_events || (home?.next_event ? [home.next_event] : []);
  const unread = notices.filter((notice) => !notice.read_at);

  return (
    <section className="today">
      <header className="today-hero">
        <div>
          <p className="kicker">{home?.greeting || "Hello"}</p>
          <h1>{user.name.split(" ")[0]}, how is this day treating you?</h1>
          <p className="lede">{user.stage}{user.stage_note ? ` · ${user.stage_note}` : ""}. Take the part of the village you need, and leave the rest.</p>
        </div>
        <button className="button button-dark" type="button" onClick={() => onOpen("circles", "posts")}>
          Write to your circle
        </button>
      </header>

      {error && <div className="inline-alert" role="alert">{error}</div>}

      {unread.length > 0 && (
        <section className="for-you" aria-label="For you">
          <p className="kicker">For you</p>
          <ul>
            {unread.map((notice) => (
              <li key={notice.id}>
                <button type="button" onClick={() => onOpenNotice(notice)}>
                  <strong>{notice.title}</strong>
                  <span>{notice.body}</span>
                </button>
              </li>
            ))}
          </ul>
        </section>
      )}

      <div className="today-grid">
        <article className="today-card today-card-wide">
          <p className="kicker">Gatherings you can see</p>
          {upcoming.length ? (
            <ul className="gathering-list">
              {upcoming.map((event) => (
                <li key={event.id}>
                  <div>
                    <h3>{event.title}</h3>
                    <p>{formatWhen(event.starts_at)}</p>
                    <p className="quiet">{event.circle_name} · {event.location}</p>
                  </div>
                  <button className="text-link" type="button" onClick={() => onOpen("circles", "events", event.circle_id)}>
                    {event.suggested ? "See the meetup" : "Open the meetup"}
                  </button>
                </li>
              ))}
            </ul>
          ) : (
            <>
              <h2>No gathering on the calendar yet.</h2>
              <p>A short online check-in is enough to start.</p>
            </>
          )}
        </article>

        <article className="today-card">
          <p className="kicker">Your circles</p>
          {home?.circles?.length ? (
            <ul className="circle-pills">
              {home.circles.map((circle) => (
                <li key={circle.id}>
                  <button type="button" onClick={() => onOpen("circles", "posts", circle.id)}>{circle.name}</button>
                </li>
              ))}
            </ul>
          ) : (
            <>
              <h2>You have a seat waiting.</h2>
              <ul className="circle-pills">
                {(home?.suggestions || []).map((circle) => (
                  <li key={circle.id}>
                    <button type="button" onClick={() => onOpen("circles", "communities")}>{circle.name}</button>
                  </li>
                ))}
              </ul>
            </>
          )}
          <p className="quiet">
            {circleLimit
              ? `${usage?.circles || 0} of ${circleLimit} circles on the Village plan.`
              : "Mama Plus keeps every circle open."}
          </p>
        </article>

        <article className="today-card">
          <p className="kicker">Passing through</p>
          {home?.spotlight ? (
            <>
              <h2>{home.spotlight.title}</h2>
              <p>{home.spotlight.preview_only ? `${opensIn(home.spotlight.preview_hours, home.spotlight.preview_minutes)}. Mama Plus can see it now.` : `${home.spotlight.location} · shared by ${home.spotlight.owner_name}`}</p>
              <button className="text-link" type="button" onClick={() => onOpen("share")}>Open Mama Share</button>
            </>
          ) : (
            <h2>The share table is quiet right now.</h2>
          )}
        </article>
      </div>

      <article className="today-card today-feel">
        <div>
          <p className="kicker">Clinicians</p>
          <h2>A midwife or doctor can book the front of the shelf.</h2>
          <p>{plus ? "Your prep notes are open, and you can write to them." : "You can read their public answers. The prep note and a direct question are Mama Plus."}</p>
        </div>
        <button className="button button-outline" type="button" onClick={() => onOpen("well", "experts")}>See clinicians</button>
      </article>

      <article className="today-card today-feel">
        <div>
          <p className="kicker">Resources</p>
          <h2>{user.child_status === "expecting" ? "Prepare before the baby arrives." : "Newborn care, vaccines, and feeding."}</h2>
          <p>For mothers and fathers, including the weeks before the birth. Sources and review dates are on each note.</p>
        </div>
        <button className="button button-outline" type="button" onClick={() => onOpen("resources")}>Open resources</button>
      </article>

      <article className="today-card today-feel">
        <div>
          <p className="kicker">How you feel</p>
          <h2>{todayMood ? `Today you marked ${todayMood}.` : "You have not marked today yet."}</h2>
          <p>A private note for you. It does not go into a circle, and it is not a diagnosis.</p>
        </div>
        <button className="button button-outline" type="button" onClick={() => onOpen("well", "feel")}>Open MamaWell</button>
      </article>

      <section className="prompt-band">
        <div>
          <p className="kicker">A gentle prompt</p>
          <h2>{home?.prompt || "What do you wish someone had told you this week?"}</h2>
        </div>
        <button className="button button-outline" type="button" onClick={() => onOpen("circles", "posts")}>Answer in a circle</button>
      </section>

      <section className="guides">
        <div className="section-lead">
          <p className="kicker">Care notes</p>
          <h2>Short notes from the village, not from a clinic.</h2>
        </div>
        <div className="guide-list">
          {guides.map((guide) => {
            const locked = !guide.free && !plus;
            const open = openGuide === guide.id && !locked;
            return (
              <article key={guide.id} className={locked ? "is-locked" : ""}>
                <button
                  type="button"
                  className="guide-title"
                  onClick={() => {
                    if (locked) onUpgrade();
                    else setOpenGuide(open ? "" : guide.id);
                  }}
                >
                  <span>{guide.title}</span>
                  <small>{locked ? "Mama Plus" : open ? "Close" : "Read"}</small>
                </button>
                {open && <p>{guide.body}</p>}
              </article>
            );
          })}
        </div>
      </section>

      {!plus && (
        <section className="plus-invite">
          <div>
            <p className="kicker">Mama Plus</p>
            <h2>A private circle, a journal, and first look at what was just passed on.</h2>
            <p>KES 499 a month. The share table itself stays free.</p>
          </div>
          <button className="button button-dark" type="button" onClick={onUpgrade}>See Mama Plus</button>
        </section>
      )}
    </section>
  );
}
