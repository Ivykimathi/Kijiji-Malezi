import { useEffect, useState } from "react";
import { api } from "./api.js";

const plusPoints = [
  "Sit in as many circles as you need, including one that stays private.",
  "See Mama Share items for the first 12 hours, then everyone else can too.",
  "Save an item for later, and keep three requests open.",
  "A journal that never goes into the feed.",
  "The longer care notes, for clinic days and long nights.",
  "Visit prep notes from midwives, doctors, and counselors.",
  "Ask a clinician directly. Host sessions stay free for everyone.",
  "No sponsor note on your home."
];

const villagePoints = [
  "Two circles, and the full conversation inside them.",
  "Mama Share, after the 12-hour first look.",
  "One open request at a time, so items keep moving.",
  "Meetups, host questions, and the clinic-bag note.",
  "Clinician names and public answers. Prep notes stay on Mama Plus."
];

function money(amount) {
  return `KES ${amount.toLocaleString("en-KE")}`;
}

function longDate(value) {
  return new Date(value).toLocaleDateString("en-KE", { day: "numeric", month: "short", year: "numeric" });
}

export default function MembershipPage({ user, onUser }) {
  const [interval, setInterval] = useState("month");
  const [confirming, setConfirming] = useState(false);
  const [giftEmail, setGiftEmail] = useState("");
  const [circles, setCircles] = useState([]);
  const [circleId, setCircleId] = useState("");
  const [clinicians, setClinicians] = useState([]);
  const [clinicianId, setClinicianId] = useState("");
  const [receipts, setReceipts] = useState([]);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const plus = user.plan === "plus";

  useEffect(() => {
    let current = true;
    Promise.all([api.getCircles(), api.getClinicians(), api.receipts().catch(() => [])]).then(([circleData, clinicianData, receiptData]) => {
      if (!current) return;
      const mine = circleData.filter((circle) => circle.joined && circle.visibility !== "private");
      setCircles(mine);
      setCircleId(mine[0]?.id || "");
      setClinicians(clinicianData);
      setClinicianId(String(clinicianData[0]?.id || ""));
      setReceipts(receiptData);
    }).catch((loadError) => {
      if (current) setError(loadError.message);
    });
    return () => { current = false; };
  }, [user.id, user.plan]);

  async function confirmPlan() {
    setBusy(true);
    setError("");
    try {
      const result = await api.checkout(interval);
      onUser(result.user);
      setReceipts(await api.receipts());
      setConfirming(false);
      setNotice(`${result.receipt.label} is active. ${money(result.receipt.amount_kes)} recorded on this demo.`);
    } catch (checkoutError) {
      setError(checkoutError.message);
    } finally {
      setBusy(false);
    }
  }

  async function sendGift(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const gift = await api.giftPlus(giftEmail.trim());
      setReceipts(await api.receipts());
      setGiftEmail("");
      setNotice(`A month is on its way to ${gift.recipient_email}. ${gift.note}`);
    } catch (giftError) {
      setError(giftError.message);
    } finally {
      setBusy(false);
    }
  }

  async function hostCircle(event) {
    event.preventDefault();
    if (!circleId) return;
    setBusy(true);
    setError("");
    try {
      const hosted = await api.featureCircle(circleId);
      setReceipts(await api.receipts());
      setNotice(`Your circle will sit at the front of the village until ${longDate(hosted.featured_until)}. ${money(hosted.amount_kes)} for 30 days.`);
    } catch (hostError) {
      setError(hostError.message);
    } finally {
      setBusy(false);
    }
  }

  async function featureClinician(event) {
    event.preventDefault();
    if (!clinicianId) return;
    setBusy(true);
    setError("");
    try {
      const placed = await api.featureClinician(clinicianId);
      setClinicians(await api.getClinicians());
      setReceipts(await api.receipts());
      const name = clinicians.find((item) => String(item.id) === String(clinicianId))?.name || "This clinician";
      setNotice(`${name} stays at the front until ${longDate(placed.featured_until)}. ${money(placed.amount_kes)} for 30 days. Featuring does not confirm their credentials.`);
    } catch (featureError) {
      setError(featureError.message);
    } finally {
      setBusy(false);
    }
  }

  const amount = interval === "year" ? 3990 : 499;

  return (
    <section className="membership">
      <header className="page-intro">
        <div>
          <p className="kicker">Membership</p>
          <h1>{plus ? "You are on Mama Plus." : "The village is free. Plus is the quieter room."}</h1>
          <p>
            {plus && user.plan_until
              ? `Your month runs until ${new Date(user.plan_until).toLocaleDateString()}.`
              : "Mama Share never charges a mother for a blanket or a pack of diapers. Plus pays for the rooms around it."}
            {" "}This demo does not charge a card or send an M-Pesa prompt.
          </p>
        </div>
      </header>

      {error && <div className="inline-alert" role="alert">{error}<button type="button" onClick={() => setError("")} aria-label="Dismiss">×</button></div>}
      {notice && <div className="inline-success" role="status">{notice}</div>}

      <div className="plan-board">
        <article>
          <p className="kicker">Village</p>
          <h2>KES 0</h2>
          <ul>{villagePoints.map((point) => <li key={point}>{point}</li>)}</ul>
          {!plus && <span className="you-are-here">This is you</span>}
        </article>
        <article className="is-plus">
          <p className="kicker">Mama Plus</p>
          <h2>KES 499 <small>a month</small></h2>
          <p className="year-line">Or KES 3,990 for the year, which keeps two months.</p>
          <ul>{plusPoints.map((point) => <li key={point}>{point}</li>)}</ul>
          {plus ? <span className="you-are-here">This is you</span> : (
            <div className="interval-picker" role="group" aria-label="Choose a Mama Plus length">
              <button type="button" className={interval === "month" ? "is-on" : ""} onClick={() => setInterval("month")}>Monthly</button>
              <button type="button" className={interval === "year" ? "is-on" : ""} onClick={() => setInterval("year")}>Yearly</button>
            </div>
          )}
          <button className="button button-dark" type="button" onClick={() => setConfirming(true)}>
            {plus ? "Add more time" : "Become Mama Plus"}
          </button>
        </article>
      </div>

      {confirming && (
        <form className="confirm-sheet" onSubmit={(event) => { event.preventDefault(); confirmPlan(); }}>
          <h2>Confirm {interval === "year" ? "a year" : "one month"} of Mama Plus</h2>
          <p className="price-line">{money(amount)}</p>
          <p>This demo does not charge a card and does not send an M-Pesa prompt. In the live village, M-Pesa would confirm on this screen, and then the same rooms would open.</p>
          <div className="confirm-actions">
            <button className="button button-outline" type="button" onClick={() => setConfirming(false)}>Not now</button>
            <button className="button button-dark" type="submit" disabled={busy}>{busy ? "Opening…" : "Confirm Mama Plus"}</button>
          </div>
        </form>
      )}

      <div className="money-grid">
        <form className="money-card" onSubmit={sendGift}>
          <p className="kicker">Gift a month</p>
          <h2>Send Mama Plus to someone who just had a baby.</h2>
          <p>KES 499. If she already has an account, the month starts now. If she does not, it waits on her email.</p>
          <label>
            Her email
            <input type="email" value={giftEmail} onChange={(event) => setGiftEmail(event.target.value)} placeholder="her@example.com" required />
          </label>
          <button className="button button-dark" type="submit" disabled={busy}>Gift a month</button>
        </form>

        <form className="money-card" onSubmit={hostCircle}>
          <p className="kicker">Host a circle</p>
          <h2>Put your mother-group at the front for 30 days.</h2>
          <p>KES 1,500. For a doula, a clinic circle, or a group you already run. Private circles stay quiet and cannot be hosted.</p>
          {circles.length === 0 ? (
            <p>Join a public circle first, then you can host it.</p>
          ) : (
            <label>
              Which circle
              <select value={circleId} onChange={(event) => setCircleId(event.target.value)}>
                {circles.map((circle) => <option key={circle.id} value={circle.id}>{circle.name}</option>)}
              </select>
            </label>
          )}
          <button className="button button-outline" type="submit" disabled={busy || !circleId}>Host for 30 days</button>
        </form>

        <form className="money-card" onSubmit={featureClinician}>
          <p className="kicker">Feature a clinician</p>
          <h2>Put a midwife or doctor at the front for 30 days.</h2>
          <p>KES 2,500. A clinic pays for the place. Mama Plus still unlocks the prep note and the question. Featuring does not confirm credentials. The care desk does that.</p>
          <label>
            Which clinician
            <select value={clinicianId} onChange={(event) => setClinicianId(event.target.value)}>
              {clinicians.map((clinician) => (
                <option key={clinician.id} value={clinician.id}>{clinician.name} · {clinician.role}</option>
              ))}
            </select>
          </label>
          <button className="button button-outline" type="submit" disabled={busy || !clinicianId}>Feature for 30 days</button>
        </form>
      </div>

      {receipts.length > 0 && (
        <section className="receipts">
          <h2>On this demo</h2>
          <ul>
            {receipts.map((receipt) => (
              <li key={receipt.id}>
                <span>{receipt.detail}</span>
                <strong>{money(receipt.amount_kes)}</strong>
              </li>
            ))}
          </ul>
        </section>
      )}
    </section>
  );
}
