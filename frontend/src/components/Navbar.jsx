import React, { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Hexagon, Menu, Shield, Sparkles, X } from 'lucide-react';
import { getAIStatus } from '../services/api.js';

const ANCHOR_ITEMS = [
  { label: 'About', hash: 'about' },
  { label: 'Projects', hash: 'projects' },
  { label: 'Skills', hash: 'skills' },
  { label: 'Experience', hash: 'experience' },
  { label: 'Education', hash: 'education' },
  { label: 'Contact', hash: 'contact' },
];

export default function Navbar({ brandName = 'Vinothini R' }) {
  const [scrolled, setScrolled] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const [aiStatus, setAiStatus] = useState({
    label: 'AI checking...',
    mode: 'demo',
    title: 'Checking AI backend status...',
  });
  const location = useLocation();
  const navigate = useNavigate();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  useEffect(() => {
    let active = true;
    let retryTimer = null;

    const checkStatus = (attempt = 0) => {
      getAIStatus()
        .then((status) => {
          if (!active || !status) return;
          const provider = status.active_provider || 'demo';
          const isDemo = Boolean(status.demo_mode) || provider === 'demo';
          setAiStatus({
            label: isDemo ? 'AI: Demo Mode' : `AI: ${provider.toUpperCase()}`,
            mode: isDemo ? 'demo' : 'live',
            title: isDemo
              ? 'Demo fallback active — open AI Tools Lab to inspect provider status'
              : `Connected to ${provider.toUpperCase()} — open AI Tools Lab`,
          });
        })
        .catch(() => {
          if (!active) return;
          if (attempt === 0) {
            setAiStatus({
              label: 'AI: Waking API…',
              mode: 'demo',
              title: 'Live API is waking up — retrying shortly',
            });
            retryTimer = window.setTimeout(() => {
              if (active) checkStatus(1);
            }, 12000);
          } else {
            setAiStatus({
              label: 'AI: Offline Demo',
              mode: 'offline',
              title: 'Live API is waking up or unreachable — open AI Tools Lab to retry',
            });
          }
        });
    };

    checkStatus(0);
    return () => {
      active = false;
      if (retryTimer) window.clearTimeout(retryTimer);
    };
  }, []);

  useEffect(() => {
    setMenuOpen(false);
  }, [location.pathname, location.hash]);

  const handleAnchorClick = (hash) => {
    setMenuOpen(false);
    if (location.pathname !== '/') {
      navigate(`/#${hash}`);
      return;
    }
    document.getElementById(hash)?.scrollIntoView({ behavior: 'smooth' });
  };

  const parts = brandName.trim().split(/\s+/);
  const firstWord = parts[0] || 'Vinothini';
  const restWords = parts.slice(1).join(' ');

  return (
    <>
      <header className={`navbar${scrolled ? ' navbar--scrolled' : ''}`}>
        <div className="navbar__inner">
          <Link to="/" className="navbar__brand" aria-label={`${brandName} Home`}>
            <span className="navbar__logo" aria-hidden="true">
              <Hexagon size={18} strokeWidth={2.2} />
            </span>
            <span>
              {firstWord}
              {restWords ? (
                <>
                  {' '}
                  <span className="navbar__brand-accent">{restWords}</span>
                </>
              ) : null}
            </span>
          </Link>

          <nav className="navbar__links" aria-label="Primary Navigation">
            {ANCHOR_ITEMS.map((item) => (
              <button
                key={item.hash}
                type="button"
                className="navbar__link"
                style={{ background: 'transparent', border: 'none' }}
                onClick={() => handleAnchorClick(item.hash)}
              >
                {item.label}
              </button>
            ))}

            <Link
              to="/ai-lab"
              className={`navbar__link navbar__link--highlight${
                location.pathname === '/ai-lab' ? ' navbar__link--active' : ''
              }`}
            >
              <Sparkles size={14} />
              AI Lab
            </Link>

            <Link
              to="/admin"
              className={`navbar__link${
                location.pathname === '/admin' ? ' navbar__link--active' : ''
              }`}
              style={{ display: 'inline-flex', alignItems: 'center', gap: '0.32rem' }}
            >
              <Shield size={14} />
              Admin
            </Link>
          </nav>

          <div className="navbar__actions">
            <Link
              to="/ai-lab"
              className="ai-status-pill"
              title={aiStatus.title}
            >
              <span
                className={`ai-status-dot${
                  aiStatus.mode === 'demo'
                    ? ' ai-status-dot--demo'
                    : aiStatus.mode === 'offline'
                    ? ' ai-status-dot--offline'
                    : ''
                }`}
              />
              <span>{aiStatus.label}</span>
            </Link>

            <button
              type="button"
              className="navbar__toggle"
              aria-label={menuOpen ? 'Close navigation menu' : 'Open navigation menu'}
              aria-expanded={menuOpen}
              onClick={() => setMenuOpen((prev) => !prev)}
            >
              {menuOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </div>
      </header>

      <div
        className={`navbar__mobile-panel${menuOpen ? ' navbar__mobile-panel--open' : ''}`}
        aria-label="Mobile Navigation"
      >
        {ANCHOR_ITEMS.map((item) => (
          <button
            key={item.hash}
            type="button"
            className="navbar__link"
            style={{
              background: 'transparent',
              border: 'none',
              textAlign: 'left',
              padding: '0.7rem 0.8rem',
            }}
            onClick={() => handleAnchorClick(item.hash)}
          >
            {item.label}
          </button>
        ))}

        <Link
          to="/ai-lab"
          className="navbar__link navbar__link--highlight"
          style={{ padding: '0.7rem 0.9rem' }}
        >
          <Sparkles size={15} />
          AI Tools Lab
        </Link>

        <Link
          to="/admin"
          className="navbar__link"
          style={{
            padding: '0.7rem 0.9rem',
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.4rem',
          }}
        >
          <Shield size={15} />
          Admin Studio
        </Link>

        <div className="ai-status-pill" style={{ width: 'fit-content', marginTop: '0.35rem' }}>
          <span
            className={`ai-status-dot${
              aiStatus.mode === 'demo'
                ? ' ai-status-dot--demo'
                : aiStatus.mode === 'offline'
                ? ' ai-status-dot--offline'
                : ''
            }`}
          />
          <span>{aiStatus.label}</span>
        </div>
      </div>
    </>
  );
}
