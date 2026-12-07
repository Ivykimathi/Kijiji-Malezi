import { useState } from "react";
import { api } from "./api.js";
import Mark from "./Mark.jsx";

const stages = ["Pregnancy", "Newborn", "First year", "Toddler", "Caregiver"];

const stories = [
  {
    title: "A circle for your season",
    text: "Pregnancy, the first weeks, the long first year. Sit with mamas who are in it now, not a crowd of everyone at once."
  },
  {
    title: "Pass on what still has life",
    text: "Wraps, bottles, a blanket that is finished with your house. Mama Share is a handover between mothers. Nothing on it is for sale."
  },
  {
    title: "Company, when you want it",
    text: "A short online check-in or a public meetup. Come to listen. Leave when the baby says so."
  }
];

export default function AuthPage({ onSignedIn }) {
  const [mode, setMode] = useState("landing");
  const [showPassword, setShowPassword] = useState(false);
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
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
          stage: String(form.get("stage") || "Pregnancy"),
          stage_note: String(form.get("stage_note") || "")
        })
        : await api.login({
          email: String(form.get("email") || ""),
          password: String(form.get("password") || "")
        });
      onSignedIn(result.user);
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
            <small>A village for mothers</small>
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
              <p className="kicker">For the mother who is in it today</p>
              <h1>It takes a village. <em>This one is yours.</em></h1>
              <p className="lede">
                Ask the question you have been saving. Pass on the wrap that still has wear in it.
                Sit with a mama who is a few weeks ahead of you.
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

            <article className="hero-card" aria-label="A conversation already happening">
              <header>
                <span>Expecting Mothers</span>
                <span className="live-dot">Open now</span>
              </header>
              <div className="hero-post">
                <span className="avatar">W</span>
                <div>
                  <strong>Wanjiku</strong>
                  <small>A question · pregnancy</small>
                  <h2>What helped you feel ready for your first visit?</h2>
                  <p>I am making a little list. What did you find useful to ask?</p>
                </div>
              </div>
              <div className="hero-reply">
                <span className="avatar avatar-sage">A</span>
                <p><strong>Akinyi</strong> Writing the questions down beforehand helped me remember what mattered.</p>
              </div>
              <footer>
                <span>Mama Share</span>
                <strong>A knitted blanket is waiting in Eastleigh</strong>
              </footer>
            </article>
          </section>

          <section className="story-band" id="stories">
            <div className="section-lead">
              <p className="kicker">What the village is for</p>
              <h2>Company, practical help, and room to go slowly.</h2>
            </div>
            <div className="story-grid">
              {stories.map((story) => (
                <article key={story.title}>
                  <h3>{story.title}</h3>
                  <p>{story.text}</p>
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
            <p className="kicker">{isRegistering ? "A minute, then you are in" : "Welcome back"}</p>
            <h1>{isRegistering ? "Tell the village your name." : "Come back in."}</h1>
            <div className="auth-switch" role="group" aria-label="Sign in or join">
              <button type="button" className={!isRegistering ? "is-on" : ""} onClick={() => switchMode("login")}>Sign in</button>
              <button type="button" className={isRegistering ? "is-on" : ""} onClick={() => switchMode("register")}>Join</button>
            </div>
            {isRegistering && (
              <>
                <label>
                  The name other mamas will see
                  <input name="name" autoComplete="name" maxLength={50} placeholder="Amina" required />
                </label>
                <div className="form-row">
                  <label>
                    Where you are
                    <select name="stage" defaultValue="Pregnancy">
                      {stages.map((stage) => <option key={stage}>{stage}</option>)}
                    </select>
                  </label>
                  <label>
                    A short note <span className="optional">optional</span>
                    <input name="stage_note" maxLength={80} placeholder="Due in June" />
                  </label>
                </div>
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
              {busy ? "One moment…" : isRegistering ? "Create my place" : "Sign in"}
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
