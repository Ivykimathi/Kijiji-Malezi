import { useState } from "react";
import { api } from "./api.js";
import Mark from "./Mark.jsx";

const stories = [
  {
    title: "A circle for your season",
    text: "Pregnancy, the first weeks, the long first year. Sit with mamas who are in it now, not a crowd of everyone at once.",
    image: "/landing/circle-mothers.jpg",
    alt: "Two mothers sharing tea, one pregnant and one holding a baby"
  },
  {
    title: "Pass on what still has life",
    text: "Wraps, bottles, a blanket that is finished with your house. Give it, or let it go at a throwaway price.",
    image: "/landing/baby-clothes.jpg",
    alt: "A folded lilac wrap, a knitted blanket, and a pair of baby booties"
  },
  {
    title: "Company, when you want it",
    text: "A short online check-in or a public meetup. Come to listen. Leave when the baby says so.",
    image: "/landing/quiet-visit.jpg",
    alt: "A mother sitting by a window with her baby on her lap"
  }
];

export default function AuthPage({ onSignedIn }) {
  const [mode, setMode] = useState("landing");
  const [showPassword, setShowPassword] = useState(false);
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  const [planChoice, setPlanChoice] = useState("free");
  const [parentRole, setParentRole] = useState("mom");
  const [childStatus, setChildStatus] = useState("expecting");
  const [dueOn, setDueOn] = useState("");
  const [bornOn, setBornOn] = useState("");
  const isRegistering = mode === "register";

  function switchMode(nextMode) {
    setMode(nextMode);
    setNotice("");
    setShowPassword(false);
  }

  async function enterAs(email, password) {
    setBusy(true);
    setNotice("");
    try {
      const result = await api.login({ email, password });
      onSignedIn(result.user);
    } catch (error) {
      setNotice(error.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setBusy(true);
    setNotice("");
    try {
      const result = isRegistering
        ? await api.register({
          name: String(form.get("name") || ""),
          email: String(form.get("email") || ""),
          password: String(form.get("password") || ""),
          stage_note: String(form.get("stage_note") || ""),
          plan: planChoice === "plus" ? "plus" : "free",
          parent_role: parentRole,
          child_status: childStatus,
          due_on: childStatus === "expecting" ? dueOn : "",
          child_born_on: childStatus === "born" ? bornOn : ""
        })
        : await api.login({
          email: String(form.get("email") || ""),
          password: String(form.get("password") || "")
        });
      onSignedIn(result.user, isRegistering ? { fresh: true } : undefined);
    } catch (error) {
      setNotice(error.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="landing">
      <header className="landing-bar">
        <a className="brand" href="#top" onClick={(event) => { event.preventDefault(); switchMode("landing"); }}>
          <Mark />
          <span className="brand-copy">
            <strong>Malezi Kijiji</strong>
            <small>A village for mothers and fathers</small>
          </span>
        </a>
        {mode === "landing" && (
          <nav className="landing-links" aria-label="On this page">
            <a href="#stories">In the village</a>
            <a href="#plans">Mama Plus</a>
          </nav>
        )}
        <div className="landing-bar-actions">
          {mode !== "landing" && (
            <button className="text-link" type="button" onClick={() => switchMode("landing")}>Back</button>
          )}
          <button className="text-link" type="button" onClick={() => switchMode("login")}>Sign in</button>
          <button className="button button-dark" type="button" onClick={() => switchMode("register")}>Join</button>
        </div>
      </header>

      {mode === "landing" ? (
        <>
          <section className="hero" id="top">
            <div className="hero-copy">
              <p className="kicker">For the parent who is in it today</p>
              <h1>It takes a village. <em>This one is yours.</em></h1>
              <p className="lede">
                Mothers and fathers can join before the baby is born and open Resources to prepare.
                Ask the question you have been saving. Pass on the wrap that still has wear in it.
              </p>
              <div className="hero-actions">
                <button className="button button-dark" type="button" onClick={() => switchMode("register")}>
                  Join the village
                </button>
                <button className="button button-outline" type="button" disabled={busy} onClick={() => enterAs("amina@malezi.test", "welcome123")}>
                  Look around as Amina
                </button>
              </div>
              <p className="hero-note">Amina is expecting. Njeri, on Mama Plus, is six weeks in. Both are here so you can see the difference.</p>
            </div>
            <figure className="hero-stage">
              <img
                className="hero-photo"
                src="/landing/hero-wide.jpg"
                alt="A mother holding her newborn, wrapped in a lilac cloth, beside a window"
              />
            </figure>
          </section>

          <section className="village-now" aria-label="A conversation already happening">
            <article>
              <header>
                <span className="avatar">W</span>
                <div>
                  <strong>Wanjiku</strong>
                  <small>Expecting Mothers · open now</small>
                </div>
              </header>
              <p>What helped you feel ready for your first visit?</p>
            </article>
            <article>
              <header>
                <span className="avatar avatar-sage">A</span>
                <div>
                  <strong>Akinyi</strong>
                  <small>Wrote back</small>
                </div>
              </header>
              <p>Writing the questions down beforehand helped me remember what mattered.</p>
            </article>
            <article>
              <header>
                <span className="avatar">M</span>
                <div>
                  <strong>Mama Share</strong>
                  <small>Eastleigh</small>
                </div>
              </header>
              <p>A knitted blanket is waiting in Eastleigh.</p>
            </article>
          </section>

          <section className="story-band" id="stories">
            <div className="section-lead">
              <p className="kicker">What the village is for</p>
              <h2>Company, practical help, and room to go slowly.</h2>
            </div>
            <div className="story-grid">
              {stories.map((story) => (
                <article className="story-card" key={story.title}>
                  <img src={story.image} alt={story.alt} />
                  <div>
                    <h3>{story.title}</h3>
                    <p>{story.text}</p>
                  </div>
                </article>
              ))}
            </div>
          </section>

          <section className="plan-tease" id="plans">
            <div>
              <p className="kicker">Two ways to be here</p>
              <h2>The village is free. Mama Plus is the quieter room.</h2>
              <p>Giving and receiving on Mama Share stays free. Plus is for a private circle, a journal, first look, and the clinician prep notes.</p>
            </div>
            <div className="plan-pair">
              <article>
                <span>Village</span>
                <strong>KES 0</strong>
                <p>Two circles, the conversation, and one open request at a time.</p>
              </article>
              <article className="is-plus">
                <span>Mama Plus</span>
                <strong>KES 499 <small>/ month</small></strong>
                <p>Every circle, the journal, first look, and questions for a clinician.</p>
              </article>
            </div>
          </section>

          <section className="care-strip">
            <h2>This is peer company, not a clinic.</h2>
            <p>Share only what you want shared. Meet in public when you hand something over. For a health worry, call a qualified health worker. Stories here are personal, not medical advice.</p>
          </section>
          <footer className="landing-foot">
            <span>Malezi Kijiji</span>
            <span>No mother has to figure the day out alone.</span>
          </footer>
        </>
      ) : (
        <section className="auth-wrap">
          <form className="auth-card" onSubmit={handleSubmit}>
            <p className="kicker">{isRegistering ? "A new place in the village" : "You already have a place"}</p>
            <h1>{isRegistering ? "Tell the village your name." : "Come back in."}</h1>
            <p className="auth-hint">
              {isRegistering
                ? "Join is for a mother or a father. You can join before the baby is born."
                : "Sign in is for a parent who already joined. The plan stays as they chose it."}
            </p>
            <div className="auth-switch" role="group" aria-label="Sign in or join">
              <button type="button" className={!isRegistering ? "is-on" : ""} onClick={() => switchMode("login")}>Sign in</button>
              <button type="button" className={isRegistering ? "is-on" : ""} onClick={() => switchMode("register")}>Join</button>
            </div>
            {!isRegistering && (
              <button className="text-link auth-switch-link" type="button" onClick={() => switchMode("register")}>
                New here? Join and choose Village or Mama Plus
              </button>
            )}
            {isRegistering && (
              <>
                <label>
                  The name other parents will see
                  <input name="name" autoComplete="name" maxLength={50} placeholder="Amina" required />
                </label>
                <fieldset className="plan-choice">
                  <legend>You are</legend>
                  <label className={parentRole === "mom" ? "is-on" : ""}>
                    <input type="radio" name="parent_role" checked={parentRole === "mom"} onChange={() => setParentRole("mom")} />
                    <span><strong>A mother</strong><small>Joining for yourself and the baby.</small></span>
                  </label>
                  <label className={parentRole === "dad" ? "is-on" : ""}>
                    <input type="radio" name="parent_role" checked={parentRole === "dad"} onChange={() => setParentRole("dad")} />
                    <span><strong>A father</strong><small>Joining for yourself and the baby.</small></span>
                  </label>
                </fieldset>
                <fieldset className="plan-choice">
                  <legend>The baby</legend>
                  <label className={childStatus === "expecting" ? "is-on" : ""}>
                    <input type="radio" name="child_status" checked={childStatus === "expecting"} onChange={() => setChildStatus("expecting")} />
                    <span><strong>Still on the way</strong><small>Open Resources and prepare.</small></span>
                  </label>
                  <label className={childStatus === "born" ? "is-on" : ""}>
                    <input type="radio" name="child_status" checked={childStatus === "born"} onChange={() => setChildStatus("born")} />
                    <span><strong>Already born</strong><small>Add the birth date for the schedules.</small></span>
                  </label>
                </fieldset>
                {childStatus === "born" ? (
                  <label>
                    Child's birth date
                    <input name="child_born_on" type="date" value={bornOn} max={new Date().toISOString().slice(0, 10)} onChange={(event) => setBornOn(event.target.value)} required />
                  </label>
                ) : (
                  <label>
                    Due date <span className="optional">optional</span>
                    <input name="due_on" type="date" value={dueOn} onChange={(event) => setDueOn(event.target.value)} />
                  </label>
                )}
                <label>
                  A short note <span className="optional">optional</span>
                  <input name="stage_note" maxLength={80} placeholder="First baby" />
                </label>
                <fieldset className="plan-choice">
                  <legend>How you want to be here</legend>
                  <label className={planChoice === "free" ? "is-on" : ""}>
                    <input
                      type="radio"
                      name="plan"
                      value="free"
                      checked={planChoice === "free"}
                      onChange={() => setPlanChoice("free")}
                    />
                    <span>
                      <strong>Village</strong>
                      <small>Free. Two circles, the conversation, and one open Mama Share request.</small>
                    </span>
                  </label>
                  <label className={planChoice === "plus" ? "is-on" : ""}>
                    <input
                      type="radio"
                      name="plan"
                      value="plus"
                      checked={planChoice === "plus"}
                      onChange={() => setPlanChoice("plus")}
                    />
                    <span>
                      <strong>Mama Plus · KES 499 a month</strong>
                      <small>Every circle, the journal, first look, and questions for a clinician.</small>
                    </span>
                  </label>
                </fieldset>
                <p className="auth-hint">This demo records the choice. It does not charge a card or send an M-Pesa prompt.</p>
              </>
            )}
            <label>
              Email
              <input name="email" type="email" autoComplete="email" placeholder="you@example.com" required />
            </label>
            <label>
              Password
              <span className="password-row">
                <input
                  name="password"
                  type={showPassword ? "text" : "password"}
                  autoComplete={isRegistering ? "new-password" : "current-password"}
                  minLength={isRegistering ? 8 : undefined}
                  placeholder={isRegistering ? "At least 8 characters" : "Your password"}
                  required
                />
                <button type="button" onClick={() => setShowPassword((value) => !value)}>
                  {showPassword ? "Hide" : "Show"}
                </button>
              </span>
            </label>
            {isRegistering && (
              <label className="consent">
                <input name="care" type="checkbox" required />
                <span>I will be kind, keep private details private, and remember this is not medical care.</span>
              </label>
            )}
            <button className="button button-dark auth-submit" type="submit" disabled={busy}>
              {busy ? "One moment…" : isRegistering ? (planChoice === "plus" ? "Come in on Mama Plus" : "Come in on Village") : "Sign in"}
            </button>
            {notice && <p className="form-notice" role="status">{notice}</p>}
            <div className="demo-row">
              <button type="button" disabled={busy} onClick={() => enterAs("amina@malezi.test", "welcome123")}>Enter as Amina</button>
              <button type="button" disabled={busy} onClick={() => enterAs("njeri@malezi.test", "welcome123")}>Enter as Njeri, Plus</button>
              <button type="button" disabled={busy} onClick={() => enterAs("care@malezi.test", "village-care")}>Care desk</button>
            </div>
          </form>
        </section>
      )}
    </main>
  );
}
