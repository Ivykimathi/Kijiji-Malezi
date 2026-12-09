import { useEffect, useState } from "react";
import { api } from "./api.js";

const fallbackTopics = [
  { id: "prepare", label: "Prepare" },
  { id: "neonate", label: "Neonate" },
  { id: "general_care", label: "Newborn care" },
  { id: "feeding", label: "Feeding" },
  { id: "danger_signs", label: "Danger signs" },
  { id: "vaccines", label: "Vaccines" }
];

const fallbackAges = [
  { id: "all", label: "Any time" },
  { id: "before_birth", label: "Before birth" },
  { id: "birth", label: "At birth" },
  { id: "first_month", label: "First month" },
  { id: "one_to_six_months", label: "1 to 6 months" },
  { id: "six_to_twelve_months", label: "6 to 12 months" }
];

function formatDay(value) {
  if (!value) return "";
  return new Intl.DateTimeFormat("en-KE", { day: "numeric", month: "short", year: "numeric" }).format(
    new Date(`${value}T00:00:00`)
  );
}

function ageGroupFor(user) {
  if (user.child_status === "expecting") return "before_birth";
  if (user.child_status !== "born" || !user.child_born_on) return "all";
  const born = new Date(`${user.child_born_on}T00:00:00`);
  const days = Math.floor((Date.now() - born.getTime()) / 86400000);
  if (Number.isNaN(days) || days < 0) return "all";
  if (days < 2) return "birth";
  if (days < 31) return "first_month";
  if (days < 183) return "one_to_six_months";
  if (days < 366) return "six_to_twelve_months";
  return "all";
}

function matchesAge(item, age) {
  if (!age || age === "all") return true;
  const groups = item.age_groups || (item.age_group ? [item.age_group] : []);
  return groups.includes(age) || groups.includes("all");
}

function SourceLine({ item }) {
  return (
    <p className="source-line">
      Source: {item.source_name}. Reviewed {formatDay(item.reviewed_on)}. {item.review_note}
      {item.source_url && <> <a href={item.source_url}>Read the source</a></>}
    </p>
  );
}

function ArticleList({ articles, topicLabels }) {
  return articles.map((article) => (
    <article className="guidance-item" key={article.id}>
      <p className="kicker">{topicLabels[article.topic] || "Resources"}</p>
      <h2>{article.title}</h2>
      <p>{article.body}</p>
      <SourceLine item={article} />
    </article>
  ));
}

function VisitList({ visits }) {
  return visits.map((visit) => (
    <article className="guidance-item" key={visit.id}>
      <div className="guidance-item-top">
        <strong>{visit.age_label}</strong>
      </div>
      <p>{visit.vaccines.join(", ")}</p>
      <p>{visit.protects_against}</p>
      <p>{visit.notes}</p>
      <SourceLine item={visit} />
    </article>
  ));
}

export default function ResourcesPage({ user, onOpenCheckin }) {
  const [library, setLibrary] = useState(null);
  const [topic, setTopic] = useState(user.child_status === "expecting" ? "prepare" : "neonate");
  const [age, setAge] = useState(() => ageGroupFor(user));
  const [error, setError] = useState("");

  useEffect(() => {
    let current = true;
    api.guidanceLibrary().then((data) => {
      if (current) setLibrary(data);
    }).catch((loadError) => {
      if (current) setError(loadError.message);
    });
    return () => { current = false; };
  }, [user.id]);

  const topics = library?.topics?.length ? library.topics : fallbackTopics;
  const ages = library?.ages?.length ? library.ages : fallbackAges;
  const topicLabels = Object.fromEntries(topics.map((item) => [item.id, item.label]));
  const articles = (library?.articles || []).filter((item) => matchesAge(item, age));
  const visits = (library?.vaccination_visits || []).filter((item) => matchesAge(item, age));
  const inTopic = (id) => articles.filter((item) => item.topic === id);

  return (
    <section className="resources-page">
      <header className="page-intro">
        <div>
          <p className="kicker">Resources</p>
          <h1>{user.child_status === "expecting" ? "Prepare before the baby arrives." : "Care information for this season."}</h1>
          <p>
            Mothers and fathers can read this before the birth and after it.
            Health notes name their source. They do not diagnose, and they are not a medical record.
          </p>
        </div>
      </header>
      {error && <div className="inline-alert" role="alert">{error}</div>}
      {library && <p className="source-line">{library.disclaimer}</p>}
      <div className="resource-filters">
        <label>
          Topic
          <select aria-label="Resource topic" value={topic} onChange={(event) => setTopic(event.target.value)}>
            {topics.map((item) => (
              <option key={item.id} value={item.id}>{item.label}</option>
            ))}
          </select>
        </label>
        <label>
          Age
          <select aria-label="Age" value={age} onChange={(event) => setAge(event.target.value)}>
            {ages.map((item) => (
              <option key={item.id} value={item.id}>{item.label}</option>
            ))}
          </select>
        </label>
      </div>
      {!library && !error && <p>Opening resources…</p>}
      {library && topic === "neonate" ? (
        <div className="neonate-block">
          <header>
            <p className="kicker">Neonate</p>
            <h2>Newborn care and health information</h2>
            <p>
              Education for mothers and fathers: newborn care, feeding, danger signs, and the Kenya childhood vaccine reading.
              It is not an electronic medical record, and it does not diagnose. The child welfare clinic card is the record of vaccines given.
            </p>
          </header>
          <section className="neonate-section" aria-label="Newborn care">
            <h2>Newborn care</h2>
            <ArticleList articles={inTopic("general_care")} topicLabels={topicLabels} />
          </section>
          <section className="neonate-section" aria-label="Feeding">
            <h2>Feeding</h2>
            <ArticleList articles={inTopic("feeding")} topicLabels={topicLabels} />
          </section>
          <section className="neonate-section" aria-label="Danger signs">
            <h2>Danger signs</h2>
            <div className="inline-alert" role="status">
              <span>If a danger sign is present, seek medical attention at the nearest health facility. This page does not diagnose.</span>
            </div>
            <ArticleList articles={inTopic("danger_signs")} topicLabels={topicLabels} />
          </section>
          <section className="neonate-section" aria-label="Vaccination">
            <h2>Vaccination</h2>
            <p>
              This is the national reading for the age you chose, not a date stamped for one child.
              {" "}
              <button className="text-link" type="button" onClick={onOpenCheckin}>Open the predicted dates under How I feel</button>
              {" "}
              after you add a birth date.
            </p>
            <ArticleList articles={inTopic("vaccines")} topicLabels={topicLabels} />
            <VisitList visits={visits} />
            {age === "all" && <p className="source-line">{library?.schedule_footnote}</p>}
          </section>
        </div>
      ) : topic === "vaccines" ? (
        <div className="guidance-list">
          <p>
            This is the national reading, by age, not the dates for one child.
            {" "}
            <button className="text-link" type="button" onClick={onOpenCheckin}>Open the predicted dates under How I feel</button>
            {" "}
            after you add a birth date.
          </p>
          <ArticleList articles={inTopic("vaccines")} topicLabels={topicLabels} />
          <VisitList visits={visits} />
          <p className="source-line">{library?.schedule_footnote}</p>
        </div>
      ) : (
        <div className="guidance-list">
          {topic === "danger_signs" && (
            <div className="inline-alert" role="status">
              <span>If a danger sign is present, seek medical attention at the nearest health facility. This page does not diagnose.</span>
            </div>
          )}
          {library && inTopic(topic).length === 0 && <p>Nothing in this topic for that age yet.</p>}
          <ArticleList articles={inTopic(topic)} topicLabels={topicLabels} />
        </div>
      )}
    </section>
  );
}
