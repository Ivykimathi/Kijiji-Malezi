import { useState } from "react";
import "./AuthPage.css";

const features = [
  {
    number: "01",
    title: "Kijiji Circles",
    description: "Join or create welcoming communities to ask questions, share experiences, and support one another."
  },
  {
    number: "02",
    title: "Mama Share",
    description: "Offer useful baby and maternity essentials, browse listings, and coordinate respectful exchanges."
  },
  {
    number: "03",
    title: "Meet and connect",
    description: "Find optional circle meetups and community activities when you are ready to connect in person or online."
  }
];

export default function AuthPage({ onExplore }) {
  const [mode, setMode] = useState("landing");
  const [showPassword, setShowPassword] = useState(false);
  const [notice, setNotice] = useState("");
  const isLanding = mode === "landing";
  const isRegistering = mode === "register";

  function handleSubmit(event) {
    event.preventDefault();
    setNotice(
      isRegistering
        ? "This is a preview. Your account has not been created."
        : "This is a preview. Sign-in is not connected yet."
    );
  }

  function switchMode(nextMode) {
    setMode(nextMode);
    setNotice("");
    setShowPassword(false);
  }

  return (
    <main className="welcome-page">
      <header className="welcome-header">
        <a className="welcome-brand" href="#" onClick={(event) => event.preventDefault()}>
          <span className="welcome-brand-mark" aria-hidden="true">M</span>
          <span className="welcome-brand-copy">
            <strong>Malezi Kijiji</strong>
            <small>A village of care</small>
          </span>
        </a>

        {isLanding && (
          <nav className="welcome-navigation" aria-label="Page navigation">
            <a href="#features">What we offer</a>
            <a href="#care-and-safety">Care and safety</a>
          </nav>
        )}

        <div className="welcome-actions">
          {!isLanding && (
            <button className="welcome-home-button" type="button" onClick={() => switchMode("landing")}>
              Back to home
            </button>
          )}
          <button
            className={`welcome-login-button ${mode === "login" ? "is-current" : ""}`}
            type="button"
            aria-pressed={mode === "login"}
            onClick={() => switchMode("login")}
          >
            Sign in
          </button>
          <button
            className="welcome-signup-button"
            type="button"
            aria-pressed={mode === "register"}
            onClick={() => switchMode("register")}
          >
            Sign up
          </button>
        </div>
      </header>

      {isLanding ? (
        <>
          <section className="welcome-hero">
            <div className="welcome-hero-copy">
              <p className="welcome-eyebrow"><span /> COMMUNITY, THROUGH EVERY SEASON</p>
              <h1>Care feels closer when we find <span>our people.</span></h1>
              <p className="welcome-hero-description">
                Malezi Kijiji brings parents and caregivers together to share support, practical resources, and the small moments that matter.
              </p>
              <div className="welcome-hero-actions">
                <button className="welcome-primary-button" type="button" onClick={() => switchMode("register")}>
                  Create your account <span aria-hidden="true">→</span>
                </button>
                <button className="welcome-secondary-button" type="button" onClick={onExplore}>
                  Explore the community
                </button>
              </div>
              <p className="welcome-inclusive-note">A welcoming space for mothers, fathers, and caregivers.</p>
            </div>

            <div className="welcome-preview" aria-label="A preview of the Malezi Kijiji community">
              <div className="welcome-preview-top">
                <div>
                  <span className="welcome-preview-kicker">KIJIJI CIRCLES</span>
                  <strong>A place to share</strong>
                </div>
                <span className="welcome-preview-live">COMMUNITY</span>
              </div>
              <article className="welcome-preview-post">
                <div className="welcome-preview-author">
                  <span className="welcome-avatar">A</span>
                  <span><strong>A circle member</strong><small>Question · Pregnancy</small></span>
                </div>
                <h2>What helped you feel supported?</h2>
                <p>Ask a question, share what worked for you, or simply listen.</p>
                <div className="welcome-preview-reply">
                  <span className="welcome-reply-mark">M</span>
                  <span>A kind reply can make a difference.</span>
                </div>
              </article>
              <div className="welcome-preview-share">
                <span className="welcome-share-number">02</span>
                <span><strong>Mama Share</strong><small>Pass useful essentials along.</small></span>
                <span className="welcome-share-arrow" aria-hidden="true">→</span>
              </div>
            </div>
          </section>

          <section className="welcome-features" id="features">
            <div className="welcome-section-heading">
              <p className="welcome-eyebrow">A COMMUNITY BUILT AROUND CARE</p>
              <h2>Support, connection, and practical help.</h2>
              <p>Choose what feels useful. Take part at your own pace.</p>
            </div>
            <div className="welcome-feature-grid">
              {features.map((feature) => (
                <article className="welcome-feature-card" key={feature.number}>
                  <span className="welcome-feature-number">{feature.number}</span>
                  <h3>{feature.title}</h3>
                  <p>{feature.description}</p>
                </article>
              ))}
            </div>
          </section>

          <section className="welcome-care" id="care-and-safety">
            <span className="welcome-care-mark" aria-hidden="true">i</span>
            <div>
              <h2>A community for support, not medical care.</h2>
              <p>Protect personal information, be kind, and contact a qualified health worker about health concerns. Community stories are personal experiences, not medical advice.</p>
            </div>
          </section>

          <footer className="welcome-footer">
            <span>Malezi Kijiji <i>·</i> A village of care</span>
            <span>Preview only. Sign-in and registration are not connected.</span>
          </footer>
        </>
      ) : (
        <section className="welcome-auth-area" aria-labelledby="auth-title">
          <div className="welcome-auth-card">
            <p className="welcome-eyebrow"><span /> MALEZI KIJIJI COMMUNITY</p>
            <h1 id="auth-title">{isRegistering ? "Join your community." : "Welcome back."}</h1>
            <p className="welcome-auth-intro">
              {isRegistering
                ? "Create a preview account to get started with your village of care."
                : "Sign in to continue to your community."}
            </p>

            <div className="welcome-auth-switch" role="group" aria-label="Choose sign-in or sign-up">
              <button type="button" className={!isRegistering ? "selected" : ""} aria-pressed={!isRegistering} onClick={() => switchMode("login")}>Sign in</button>
              <button type="button" className={isRegistering ? "selected" : ""} aria-pressed={isRegistering} onClick={() => switchMode("register")}>Sign up</button>
            </div>

            <form className="welcome-auth-form" onSubmit={handleSubmit}>
              {isRegistering && (
                <label htmlFor="register-name">
                  Full name
                  <input id="register-name" name="name" type="text" autoComplete="name" placeholder="Your name" maxLength={80} required />
                </label>
              )}
              <label htmlFor="auth-email">
                Email address
                <input id="auth-email" name="email" type="email" autoComplete="email" placeholder="you@example.com" required />
              </label>
              <label htmlFor="auth-password">
                <span className="welcome-password-label">
                  Password
                  {!isRegistering && <button type="button" onClick={() => setNotice("Password recovery is not available in this preview.")}>Forgot password?</button>}
                </span>
                <span className="welcome-password-field">
                  <input
                    id="auth-password"
                    name="password"
                    type={showPassword ? "text" : "password"}
                    autoComplete={isRegistering ? "new-password" : "current-password"}
                    placeholder={isRegistering ? "At least 8 characters" : "Enter your password"}
                    minLength={isRegistering ? 8 : undefined}
                    required
                  />
                  <button type="button" onClick={() => setShowPassword((visible) => !visible)} aria-label={showPassword ? "Hide password" : "Show password"}>
                    {showPassword ? "Hide" : "Show"}
                  </button>
                </span>
              </label>
              {isRegistering ? (
                <label className="welcome-consent">
                  <input name="community-guidelines" type="checkbox" required />
                  <span>I agree to treat this community with care and respect.</span>
                </label>
              ) : (
                <label className="welcome-consent">
                  <input name="remember-me" type="checkbox" />
                  <span>Remember me on this device</span>
                </label>
              )}
              <button className="welcome-primary-button welcome-auth-submit" type="submit">
                {isRegistering ? "Create account" : "Sign in"} <span aria-hidden="true">→</span>
              </button>
            </form>

            {notice && <p className="welcome-auth-notice" role="status">{notice}</p>}
            <button className="welcome-preview-link" type="button" onClick={onExplore}>Explore without an account</button>
            <p className="welcome-auth-disclaimer">Preview only. Authentication is not connected; this form does not create or access an account.</p>
          </div>
        </section>
      )}
    </main>
  );
}
