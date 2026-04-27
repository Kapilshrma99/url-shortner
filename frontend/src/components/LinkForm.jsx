import React, { useState } from "react";

const initialState = {
  original_url: "",
  custom_alias: "",
  redirect_type: 302,
  expires_at: "",
  title: "",
};

export function LinkForm({ onCreated }) {
  const [form, setForm] = useState(initialState);
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setError("");
    try {
      const payload = {
        ...form,
        expires_at: form.expires_at || null,
        custom_alias: form.custom_alias || null,
      };
      await onCreated(payload);
      setForm(initialState);
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to create short URL");
    }
  }

  return (
    <form className="panel form-grid" onSubmit={submit}>
      <h2>Create Short URL</h2>
      <input
        placeholder="https://example.com/landing-page"
        value={form.original_url}
        onChange={(e) => setForm({ ...form, original_url: e.target.value })}
        required
      />
      <input
        placeholder="Custom alias (optional)"
        value={form.custom_alias}
        onChange={(e) => setForm({ ...form, custom_alias: e.target.value })}
      />
      <input
        placeholder="Campaign title"
        value={form.title}
        onChange={(e) => setForm({ ...form, title: e.target.value })}
      />
      <input
        type="datetime-local"
        value={form.expires_at}
        onChange={(e) => setForm({ ...form, expires_at: e.target.value })}
      />
      <select
        value={form.redirect_type}
        onChange={(e) => setForm({ ...form, redirect_type: Number(e.target.value) })}
      >
        <option value={302}>302 Temporary</option>
        <option value={301}>301 Permanent</option>
      </select>
      <button type="submit">Create</button>
      {error ? <p className="error">{error}</p> : null}
    </form>
  );
}
