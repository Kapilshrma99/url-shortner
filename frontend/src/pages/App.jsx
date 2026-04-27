import React, { useEffect, useState } from "react";

import { AnalyticsDetail } from "../components/AnalyticsDetail";
import { AnalyticsChart } from "../components/AnalyticsChart";
import { AuthPanel } from "../components/AuthPanel";
import { LinkForm } from "../components/LinkForm";
import { LinkTable } from "../components/LinkTable";
import { api } from "../services/api";
import { clearSession, getStoredUser, getToken, setSession } from "../services/auth";

export function App() {
  const [user, setUser] = useState(getStoredUser());
  const [links, setLinks] = useState([]);
  const [analytics, setAnalytics] = useState({ total_clicks: 0, top_links: [] });
  const [selectedLink, setSelectedLink] = useState(null);
  const [detail, setDetail] = useState({ countries: [], devices: [], referrers: [] });

  async function loadDetail(shortCode) {
    if (!shortCode) {
      return;
    }
    const response = await api.get(`/analytics/${shortCode}`);
    setDetail(response.data);
  }

  async function loadData() {
    const [linksResponse, analyticsResponse] = await Promise.all([
      api.get("/urls"),
      api.get("/analytics/summary"),
    ]);
    setLinks(linksResponse.data);
    setAnalytics(analyticsResponse.data);
    if (linksResponse.data.length > 0) {
      const activeSelection =
        linksResponse.data.find((link) => link.short_code === selectedLink?.short_code) || linksResponse.data[0];
      setSelectedLink(activeSelection);
      await loadDetail(activeSelection.short_code);
    } else {
      setSelectedLink(null);
      setDetail({ countries: [], devices: [], referrers: [] });
    }
  }

  async function createLink(payload) {
    await api.post("/urls", payload);
    await loadData();
  }

  async function handleAuth({ mode, email, password }) {
    const endpoint = mode === "login" ? "/auth/login" : "/auth/register";
    const response = await api.post(endpoint, { email, password });
    setSession(response.data.access_token, response.data.user);
    setUser(response.data.user);
    await loadData();
  }

  async function handleSelect(link) {
    setSelectedLink(link);
    await loadDetail(link.short_code);
  }

  function logout() {
    clearSession();
    setUser(null);
    setLinks([]);
    setAnalytics({ total_clicks: 0, top_links: [] });
    setSelectedLink(null);
    setDetail({ countries: [], devices: [], referrers: [] });
  }

  useEffect(() => {
    if (!getToken()) {
      return;
    }
    loadData().catch(() => {
      clearSession();
      setUser(null);
    });
  }, []);

  if (!user) {
    return (
      <main className="layout auth-layout">
        <AuthPanel onAuthenticate={handleAuth} />
      </main>
    );
  }

  return (
    <main className="layout">
      <header className="hero panel">
        <div>
          <p className="eyebrow">Production-ready starter</p>
          <h1>URL Shortener Control Center</h1>
          <p>
            FastAPI services, Redis-backed redirects, Kafka analytics, and a React dashboard in
            one containerized workspace.
          </p>
          <p className="session-copy">Signed in as {user.email}</p>
        </div>
        <div className="metric-card">
          <span>Total Clicks</span>
          <strong>{analytics.total_clicks}</strong>
          <button type="button" className="secondary-button" onClick={logout}>
            Sign Out
          </button>
        </div>
      </header>
      <div className="grid">
        <LinkForm onCreated={createLink} />
        <AnalyticsChart data={analytics.top_links} />
      </div>
      <LinkTable links={links} selectedCode={selectedLink?.short_code} onSelect={handleSelect} />
      <AnalyticsDetail selectedLink={selectedLink} detail={detail} />
    </main>
  );
}
