import { useEffect, useState } from "react";
import { api } from "./api.js";

function formatDay(value) {
  if (!value) return "";
  return new Intl.DateTimeFormat("en-KE", { day: "numeric", month: "short", year: "numeric" }).format(
    new Date(`${value}T00:00:00`)
  );
}

export default function ChildGuidance({ user, onUser, onOpenResources }) {
  const [plan, setPlan] = useState(null);
  const [bornOn, setBornOn] = useState(user.child_born_on || "");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let current = true;
    api.childGuidance().then((data) => {
      if (current) setPlan(data);
    }).catch((loadError) => {
      if (current) setError(loadError.message);
    });
    return () => { current = false; };
  }, [user.child_born_on, user.id]);

  async function saveBirthDate(event) {
    event.preventDefault();
    try {
      setBusy(true);
      setError("");
      const updated = await api.updateProfile({
        parent_role: user.parent_role === "dad" ? "dad" : "mom",
        child_status: "born",
        child_born_on: bornOn
      });
      onUser(updated);
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setBusy(false);
    }
  }

  const today = new Date().toISOString().slice(0, 10);
  const expecting = user.child_status === "expecting" && !user.child_born_on;

  return (
    <section className="well-card guidance-card" aria-labelledby="child-guidance-title">
      <p className="kicker">For this child</p>
      <h2 id="child-guidance-title">Vaccines and milestones</h2>
      <p>
        Dates are predicted from the birth date on this account. The child welfare clinic card is the record.
        This is not a diagnosis.
      </p>
      {error && <p className="form-notice">{error}</p>}
      {!plan?.has_birth_date ? (
        <form onSubmit={saveBirthDate}>
          <p>
            {expecting
              ? "The baby is not here yet. Resources can help you prepare. When the baby is born, add the birth date and these schedules open."
              : "Add the child's birth date to see the predicted vaccine dates and milestone windows."}
          </p>
          {expecting && (
            <button className="button button-outline" type="button" onClick={onOpenResources}>Open resources</button>
          )}
          <label>
            Child's birth date
            <input type="date" value={bornOn} max={today} onChange={(event) => setBornOn(event.target.value)} required />
          </label>
          <button className="button button-dark" type="submit" disabled={busy}>
            {busy ? "Saving…" : "Save the birth date"}
          </button>
        </form>
      ) : (
        <>
          <p><strong>{plan.age_label}.</strong> Predicted from {formatDay(plan.child_born_on)}.</p>
          <p className="source-line">{plan.disclaimer}</p>
          <h3>Vaccination schedule</h3>
          <ul className="guidance-list">
            {plan.vaccinations.map((visit) => (
              <li key={visit.id} className={`guidance-item is-${visit.status}`}>
                <div className="guidance-item-top">
                  <strong>{visit.age_label}</strong>
                  <span className={`status-pill is-${visit.status}`}>{visit.status_label}</span>
                </div>
                <p>{formatDay(visit.due_on)} · {visit.vaccines.join(", ")}</p>
                <p>{visit.notes}</p>
                {visit.advice && <p>{visit.advice}</p>}
                <p className="source-line">
                  Source: {visit.source_name}. Reviewed {formatDay(visit.reviewed_on)}. {visit.review_note}
                </p>
              </li>
            ))}
          </ul>
          <p className="source-line">{plan.schedule_footnote}</p>
          <h3>Milestone check</h3>
          <ul className="guidance-list">
            {plan.milestones.map((item) => (
              <li key={item.id} className={`guidance-item is-${item.status}`}>
                <div className="guidance-item-top">
                  <strong>{item.title}</strong>
                  <span className={`status-pill is-${item.status}`}>{item.status_label}</span>
                </div>
                <p>{item.age_label}. {formatDay(item.window_starts_on)} to {formatDay(item.window_ends_on)}.</p>
                <p>{item.what_to_notice}</p>
                {item.advice && <p>{item.advice}</p>}
                <p className="source-line">
                  Source: {item.source_name}. Reviewed {formatDay(item.reviewed_on)}.
                </p>
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}
