import React, { useState } from "react";

export function AuthPanel({ onAuthenticate }) {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setError("");
    try {
      await onAuthenticate({ mode, email, password });
    } catch (err) {
      setError(err.response?.data?.detail || "Authentication failed");
    }
  }

  return (
    <section className="panel auth-panel">
      <p className="eyebrow">Access</p>
      <h1>{mode === "login" ? "Sign in to your workspace" : "Create your account"}</h1>
      <form className="form-grid" onSubmit={submit}>
        <input
          type="email"
          placeholder="name@company.com"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
        <input
          type="password"
          placeholder="Minimum 8 characters"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />
        <button type="submit">{mode === "login" ? "Sign In" : "Create Account"}</button>
      </form>
      {error ? <p className="error">{error}</p> : null}
      <p className="switch-copy">
        {mode === "login" ? "Need an account?" : "Already have an account?"}{" "}
        <button className="link-button" type="button" onClick={() => setMode(mode === "login" ? "register" : "login")}>
          {mode === "login" ? "Register" : "Sign in"}
        </button>
      </p>
    </section>
  );
}
