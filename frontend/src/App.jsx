import React, { useCallback, useEffect, useState } from 'react';
import { BrowserRouter, Route, Routes, useLocation } from 'react-router-dom';
import ErrorBoundary from './components/ErrorBoundary.jsx';
import Navbar from './components/Navbar.jsx';
import AIChatWidget from './components/AIChatWidget.jsx';
import HomePage from './pages/HomePage.jsx';
import AILabPage from './pages/AILabPage.jsx';
import AdminPage from './pages/AdminPage.jsx';
import { FALLBACK_PORTFOLIO } from './data/fallbackData.js';

function AppShell() {
  const location = useLocation();
  const [profile, setProfile] = useState(FALLBACK_PORTFOLIO.profile);
  const isAdminRoute = location.pathname.startsWith('/admin');

  const handleProfileLoaded = useCallback((loadedProfile) => {
    if (loadedProfile) {
      setProfile(loadedProfile);
    }
  }, []);

  useEffect(() => {
    if (location.hash) {
      const id = location.hash.slice(1);
      window.setTimeout(() => {
        document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' });
      }, 80);
    } else {
      window.scrollTo({ top: 0, behavior: 'auto' });
    }
  }, [location.pathname, location.hash]);

  return (
    <div className="app-shell">
      <Navbar brandName={profile?.full_name || 'Vinothini R'} />
      <main className="app-main">
        <Routes>
          <Route path="/" element={<HomePage onProfileLoaded={handleProfileLoaded} />} />
          <Route path="/ai-lab" element={<AILabPage />} />
          <Route path="/admin" element={<AdminPage />} />
          <Route path="*" element={<HomePage onProfileLoaded={handleProfileLoaded} />} />
        </Routes>
      </main>
      {!isAdminRoute ? <AIChatWidget /> : null}
    </div>
  );
}

export default function App() {
  return (
    <ErrorBoundary>
      <BrowserRouter>
        <AppShell />
      </BrowserRouter>
    </ErrorBoundary>
  );
}
